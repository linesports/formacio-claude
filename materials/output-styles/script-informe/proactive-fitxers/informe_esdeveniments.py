#!/usr/bin/env python3
"""Calcula l'ocupació i el retorn de la publicitat (ROAS) de cada esdeveniment
a partir d'entrades.csv i genera informe.md amb el rànquing i recomanacions.

Ús:  python3 informe_esdeveniments.py [entrades.csv] [informe.md]
Només fa servir la biblioteca estàndard de Python.
"""
import csv
import sys
from pathlib import Path

# Llindars per a les recomanacions (ajusta'ls si cal)
OCUPACIO_ALTA = 0.90   # a partir d'aquí, gairebé exhaurit: hi ha demanda sense cobrir
OCUPACIO_BAIXA = 0.70  # per sota d'aquí, massa seients buits
PES_OCUPACIO = 0.5     # pes de l'ocupació a la puntuació combinada (la resta és ROAS)

COLUMNES = ["esdeveniment", "data", "ciutat", "aforament", "entrades_venudes",
            "preu_mitja_eur", "inversio_publicitat_eur"]


def eur(x):
    return f"{x:,.0f} €".replace(",", ".")


def mil(x):
    return f"{x:,}".replace(",", ".")


def pct(x):
    return f"{x * 100:.1f} %".replace(".", ",")


def num(x, dec=1):
    return f"{x:.{dec}f}".replace(".", ",")


def llegeix(path):
    with open(path, newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        falten = set(COLUMNES) - set(lector.fieldnames or [])
        if falten:
            sys.exit(f"Falten columnes a {path}: {', '.join(sorted(falten))}")
        files = []
        for r in lector:
            aforament = int(r["aforament"])
            venudes = int(r["entrades_venudes"])
            preu = float(r["preu_mitja_eur"])
            inversio = float(r["inversio_publicitat_eur"])
            ingressos = venudes * preu
            files.append({
                "nom": r["esdeveniment"],
                "data": r["data"],
                "ciutat": r["ciutat"],
                "aforament": aforament,
                "venudes": venudes,
                "preu": preu,
                "inversio": inversio,
                "ingressos": ingressos,
                "ocupacio": venudes / aforament if aforament else 0.0,
                "roas": ingressos / inversio if inversio else float("inf"),
                "cost_entrada": inversio / venudes if venudes else float("inf"),
                "seients_buits": aforament - venudes,
                "ingressos_perduts": (aforament - venudes) * preu,
            })
    if not files:
        sys.exit(f"{path} no té cap fila de dades.")
    return files


def puntua(files):
    """Puntuació 0–100: ocupació i ROAS normalitzats respecte del millor."""
    max_ocu = max(f["ocupacio"] for f in files) or 1
    max_roas = max(f["roas"] for f in files) or 1
    for f in files:
        f["puntuacio"] = 100 * (PES_OCUPACIO * f["ocupacio"] / max_ocu
                                + (1 - PES_OCUPACIO) * f["roas"] / max_roas)
    return sorted(files, key=lambda f: f["puntuacio"], reverse=True)


def diagnostic(f, roas_mitja):
    """Una línia de diagnòstic per esdeveniment."""
    if f["ocupacio"] >= OCUPACIO_ALTA:
        return "Gairebé exhaurit: la demanda supera l'aforament."
    if f["ocupacio"] < OCUPACIO_BAIXA and f["roas"] < roas_mitja:
        return "Seients buits i publicitat poc rendible."
    if f["ocupacio"] < OCUPACIO_BAIXA:
        return "Molts seients buits malgrat un ROAS acceptable."
    return "Rendiment correcte."


def recomanacions(files):
    tot_inv = sum(f["inversio"] for f in files)
    tot_ing = sum(f["ingressos"] for f in files)
    roas_global = tot_ing / tot_inv
    plens = [f for f in files if f["ocupacio"] >= OCUPACIO_ALTA]
    buits = [f for f in files if f["ocupacio"] < OCUPACIO_BAIXA]
    recs = []

    if plens:
        noms = ", ".join(f["nom"] for f in plens)
        recs.append(
            f"**Apujar preus o aforament als formats que s'exhaureixen.** {noms} "
            f"han superat el {OCUPACIO_ALTA * 100:.0f} % d'ocupació: hi ha demanda que no "
            "hem cobert. Prova una pujada del 10–15 % del preu (o una franja de preu "
            "premium) o un recinte més gran. Amb aquesta ocupació, un augment de "
            "pressupost publicitari aporta poc: no hi ha seients per vendre."
        )
    if buits:
        perdut = sum(f["ingressos_perduts"] for f in buits)
        detall = "; ".join(
            f"{f['nom']} ({pct(f['ocupacio'])}, {mil(f['seients_buits'])} seients, "
            f"{eur(f['ingressos_perduts'])})" for f in buits)
        recs.append(
            f"**Dimensionar millor l'aforament dels esdeveniments fluixos.** {detall}. "
            f"En total, {eur(perdut)} en seients buits al preu mitjà. Per al proper "
            "d'aquest tipus, tria un recinte més petit o obre menys zones, i "
            "activa preus dinàmics/descomptes d'última hora a partir de 3 setmanes "
            "abans si la venda va per sota del 60 %."
        )
        cars = [f for f in buits if f["cost_entrada"] > tot_inv / sum(x["venudes"] for x in files)]
        if cars:
            noms = ", ".join(f"{f['nom']} ({num(f['cost_entrada'], 2)} €/entrada)" for f in cars)
            recs.append(
                f"**Revisar la publicitat on més car surt cada entrada.** {noms} "
                "superen el cost publicitari mitjà per entrada. Abans d'invertir-hi "
                "més, cal mesurar quins canals porten vendes (codis de descompte o "
                "enllaços UTM per canal) i retallar els que no converteixen."
            )

    millor = max(files, key=lambda f: f["roas"])
    recs.append(
        f"**Replicar el model de {millor['nom']}** (ROAS {num(millor['roas'])}, "
        f"ocupació {pct(millor['ocupacio'])}): revisa quins canals, calendari de "
        "campanya i missatges es van fer servir i aplica'ls com a punt de partida."
    )

    recs.append(
        "**Mesurar l'atribució.** El ROAS d'aquest informe atribueix *tots* els "
        "ingressos a la publicitat, cosa que la sobreestima (part del públic hauria "
        "vingut igualment). Per al proper esdeveniment, registra l'origen de cada "
        "venda per poder calcular el retorn real de cada euro invertit."
    )
    return roas_global, recs


def genera_informe(files, origen):
    ranking = puntua(files)
    tot_aforament = sum(f["aforament"] for f in files)
    tot_venudes = sum(f["venudes"] for f in files)
    tot_inv = sum(f["inversio"] for f in files)
    tot_ing = sum(f["ingressos"] for f in files)
    roas_global, recs = recomanacions(files)
    dates = sorted(f["data"] for f in files)

    L = []
    L.append("# Informe d'esdeveniments: ocupació i retorn de la publicitat\n")
    L.append(f"Font: `{origen}` · {len(files)} esdeveniments · {dates[0]} → {dates[-1]}\n")

    L.append("## Resum\n")
    L.append(f"- **Ocupació global:** {pct(tot_venudes / tot_aforament)} "
             f"({mil(tot_venudes)} de {mil(tot_aforament)} seients)")
    L.append(f"- **Ingressos per entrades:** {eur(tot_ing)}")
    L.append(f"- **Inversió en publicitat:** {eur(tot_inv)}")
    L.append(f"- **ROAS global:** {num(roas_global)} € d'ingressos per cada € de publicitat")
    L.append(f"- **Millor:** {ranking[0]['nom']} · **Pitjor:** {ranking[-1]['nom']}\n")

    L.append("## Rànquing\n")
    L.append(f"Puntuació 0–100 = {int(PES_OCUPACIO * 100)} % ocupació + "
             f"{int((1 - PES_OCUPACIO) * 100)} % ROAS, cadascun relatiu al millor esdeveniment.\n")
    L.append("| # | Esdeveniment | Data | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | € pub./entrada | Puntuació |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|")
    for i, f in enumerate(ranking, 1):
        L.append(f"| {i} | {f['nom']} | {f['data']} | {f['ciutat']} | {pct(f['ocupacio'])} | "
                 f"{eur(f['ingressos'])} | {eur(f['inversio'])} | {num(f['roas'])} | "
                 f"{num(f['cost_entrada'], 2)} | {num(f['puntuacio'], 0)} |")
    L.append("")

    L.append("## Diagnòstic per esdeveniment\n")
    for f in ranking:
        L.append(f"- **{f['nom']}:** {diagnostic(f, roas_global)}")
    L.append("")

    L.append("## Què hauríem de canviar per al proper\n")
    for i, r in enumerate(recs, 1):
        L.append(f"{i}. {r}")
    L.append("")

    L.append("## Definicions\n")
    L.append("- **Ocupació** = entrades venudes / aforament.")
    L.append("- **Ingressos** = entrades venudes × preu mitjà.")
    L.append("- **ROAS** = ingressos / inversió en publicitat.")
    L.append("- **€ pub./entrada** = inversió en publicitat / entrades venudes.")
    return "\n".join(L) + "\n"


def main():
    entrada = Path(sys.argv[1] if len(sys.argv) > 1 else "entrades.csv")
    sortida = Path(sys.argv[2] if len(sys.argv) > 2 else "informe.md")
    files = llegeix(entrada)
    sortida.write_text(genera_informe(files, entrada.name), encoding="utf-8")
    print(f"Informe generat: {sortida}")


if __name__ == "__main__":
    main()
