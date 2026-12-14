#!/usr/bin/env python3
"""Calcula ocupació i retorn de la publicitat (ROAS) per esdeveniment i genera informe.md.

Ús: python3 analitza_esdeveniments.py [entrades.csv] [informe.md]
"""
import csv
import sys
from pathlib import Path

LLINDAR_OCUPACIO_ALTA = 0.90  # per sobre: possible marge per pujar preu
LLINDAR_OCUPACIO_BAIXA = 0.70  # per sota: problema de demanda o d'aforament


def num(x, dec=0):
    """Format català: punt de milers i coma decimal."""
    return f"{x:,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def eur(x, dec=0):
    return f"{num(x, dec)} €"


def pct(x):
    return f"{num(x * 100, 1)} %"


def llista(noms):
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " i " + noms[-1]


def carrega(path):
    files = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aforament = int(r["aforament"])
            venudes = int(r["entrades_venudes"])
            preu = float(r["preu_mitja_eur"])
            publi = float(r["inversio_publicitat_eur"])
            ingressos = venudes * preu
            files.append({
                "nom": r["esdeveniment"],
                "data": r["data"],
                "ciutat": r["ciutat"],
                "aforament": aforament,
                "venudes": venudes,
                "preu": preu,
                "publi": publi,
                "ingressos": ingressos,
                "ocupacio": venudes / aforament,
                "roas": ingressos / publi if publi else float("inf"),
                "cost_entrada": publi / venudes if venudes else float("inf"),
                "places_buides": aforament - venudes,
                "ingressos_perduts": (aforament - venudes) * preu,
            })
    return files


def recomanacions(esd):
    roas_mitja = sum(e["ingressos"] for e in esd) / sum(e["publi"] for e in esd)
    cost_mitja = sum(e["publi"] for e in esd) / sum(e["venudes"] for e in esd)
    recs = []

    millors = [e for e in esd if e["ocupacio"] >= LLINDAR_OCUPACIO_ALTA and e["roas"] >= roas_mitja]
    if millors:
        noms = llista([f"**{e['nom']}**" for e in millors])
        recs.append(
            f"**Replicar el format que funciona.** {noms} combinen ocupació ≥ {pct(LLINDAR_OCUPACIO_ALTA)} "
            f"i ROAS per sobre de la mitjana ({num(roas_mitja, 1)}x). Prioritzar aquest tipus d'esdeveniment "
            f"i el seu pla de mitjans."
        )

    plens = [e for e in esd if e["ocupacio"] >= LLINDAR_OCUPACIO_ALTA]
    if plens:
        noms = llista([f"{e['nom']} ({pct(e['ocupacio'])})" for e in plens])
        recs.append(
            f"**Provar preus més alts on gairebé s'exhaureix.** {noms}: la demanda supera l'oferta. "
            f"Un augment del 10 % al preu mitjà o un tram VIP pot sumar ingressos sense més publicitat."
        )

    baixos = [e for e in esd if e["ocupacio"] < LLINDAR_OCUPACIO_BAIXA]
    for e in sorted(baixos, key=lambda e: e["ocupacio"]):
        recs.append(
            f"**Revisar {e['nom']} ({e['ciutat']}).** Ocupació {pct(e['ocupacio'])}: "
            f"{num(e['places_buides'])} places buides ≈ {eur(e['ingressos_perduts'])} no ingressats. "
            f"Valorar un recinte més petit, preus escalonats (early bird) o promocions de darrera hora."
        )

    ineficients = [e for e in esd if e["cost_entrada"] > cost_mitja * 1.25]
    for e in sorted(ineficients, key=lambda e: -e["cost_entrada"]):
        recs.append(
            f"**Reduir o redirigir la publicitat de {e['nom']}.** Cost publicitari per entrada "
            f"{eur(e['cost_entrada'], 2)} vs. mitjana {eur(cost_mitja, 2)}; ROAS {num(e['roas'], 1)}x. "
            f"Gastar més no ha omplert la sala: retallar l'abast genèric i concentrar-lo en "
            f"retargeting i públics que ja han comprat."
        )

    recs.append(
        "**Mesurar l'atribució.** El ROAS d'aquest informe atribueix *totes* les vendes a la publicitat. "
        "Per al proper esdeveniment, fer servir enllaços amb UTM o codis de descompte per canal per saber "
        "quines vendes genera realment cada inversió."
    )
    return recs, roas_mitja, cost_mitja


def genera_informe(esd, sortida):
    ranking = sorted(esd, key=lambda e: e["roas"], reverse=True)
    recs, roas_mitja, cost_mitja = recomanacions(esd)
    tot_ingressos = sum(e["ingressos"] for e in esd)
    tot_publi = sum(e["publi"] for e in esd)
    ocup_global = sum(e["venudes"] for e in esd) / sum(e["aforament"] for e in esd)

    L = ["# Informe d'esdeveniments", ""]
    L.append(f"Període: {min(e['data'] for e in esd)} – {max(e['data'] for e in esd)} · {len(esd)} esdeveniments")
    L.append("")
    L.append("## Resum")
    L.append("")
    L.append(f"- Ingressos per entrades: **{eur(tot_ingressos)}**")
    L.append(f"- Inversió en publicitat: **{eur(tot_publi)}**")
    L.append(f"- ROAS global: **{num(roas_mitja, 1)}x** (cada euro de publicitat → {eur(roas_mitja, 2)} en entrades)")
    L.append(f"- Ocupació global: **{pct(ocup_global)}**")
    L.append(f"- Cost publicitari mitjà per entrada: **{eur(cost_mitja, 2)}**")
    L.append("")
    L.append("## Rànquing per retorn de la publicitat (ROAS)")
    L.append("")
    L.append("| # | Esdeveniment | Data | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | Cost publi/entrada |")
    L.append("|--:|---|---|---|--:|--:|--:|--:|--:|")
    for i, e in enumerate(ranking, 1):
        L.append(
            f"| {i} | {e['nom']} | {e['data']} | {e['ciutat']} | {pct(e['ocupacio'])} | "
            f"{eur(e['ingressos'])} | {eur(e['publi'])} | {num(e['roas'], 1)}x | {eur(e['cost_entrada'], 2)} |"
        )
    L.append("")
    L.append("## Rànquing per ocupació")
    L.append("")
    for i, e in enumerate(sorted(esd, key=lambda e: e["ocupacio"], reverse=True), 1):
        L.append(f"{i}. {e['nom']} — {pct(e['ocupacio'])} ({num(e['venudes'])}/{num(e['aforament'])})")
    L.append("")
    L.append("## Què canviar per al proper esdeveniment")
    L.append("")
    for i, r in enumerate(recs, 1):
        L.append(f"{i}. {r}")
    L.append("")
    L.append("---")
    L.append("*ROAS = (entrades venudes × preu mitjà) / inversió en publicitat. "
             "Ocupació = entrades venudes / aforament. Generat per `analitza_esdeveniments.py`.*")
    L.append("")
    Path(sortida).write_text("\n".join(L), encoding="utf-8")


def main():
    entrada = sys.argv[1] if len(sys.argv) > 1 else "entrades.csv"
    sortida = sys.argv[2] if len(sys.argv) > 2 else "informe.md"
    esd = carrega(entrada)
    if not esd:
        sys.exit(f"No hi ha dades a {entrada}")
    genera_informe(esd, sortida)
    print(f"Informe generat: {sortida}")


if __name__ == "__main__":
    main()
