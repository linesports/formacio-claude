#!/usr/bin/env python3
"""Calcula ocupació i retorn de la publicitat per esdeveniment i genera informe.md.

Ús:  python3 informe_esdeveniments.py [entrades.csv] [informe.md]

Mètriques:
  ocupació        = entrades_venudes / aforament
  ingressos       = entrades_venudes * preu_mitja_eur
  ROAS            = ingressos / inversio_publicitat_eur
                    (atribueix TOTS els ingressos a la publicitat: és un sostre, no l'efecte incremental)
  cost per entrada = inversio_publicitat_eur / entrades_venudes
  ingressos perduts = seients buits * preu mitjà
Rànquing: puntuació = 50% ocupació + 50% ROAS, cadascun normalitzat sobre el millor valor.
"""
import csv
import sys
from statistics import mean, median

PES_OCUPACIO = 0.5
LLINDAR_PLE = 0.93      # a partir d'aquí la demanda supera l'oferta
LLINDAR_BAIX = 0.70     # per sota, sobren seients


def llegir(path):
    with open(path, newline="", encoding="utf-8") as f:
        files = list(csv.DictReader(f))
    esd = []
    for r in files:
        aforament = int(r["aforament"])
        venudes = int(r["entrades_venudes"])
        preu = float(r["preu_mitja_eur"])
        inversio = float(r["inversio_publicitat_eur"])
        ingressos = venudes * preu
        esd.append({
            "nom": r["esdeveniment"], "data": r["data"], "ciutat": r["ciutat"],
            "aforament": aforament, "venudes": venudes, "preu": preu, "inversio": inversio,
            "ocupacio": venudes / aforament,
            "ingressos": ingressos,
            "roas": ingressos / inversio if inversio else float("inf"),
            "cpe": inversio / venudes if venudes else float("inf"),
            "perduts": (aforament - venudes) * preu,
        })
    return esd


def puntuar(esd):
    max_oc = max(e["ocupacio"] for e in esd)
    max_roas = max(e["roas"] for e in esd)
    for e in esd:
        e["punts"] = 100 * (PES_OCUPACIO * e["ocupacio"] / max_oc
                            + (1 - PES_OCUPACIO) * e["roas"] / max_roas)
    esd.sort(key=lambda e: e["punts"], reverse=True)
    return esd


def correlacio(xs, ys):
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return num / den if den else 0.0


def eur(x):
    return f"{x:,.0f} €".replace(",", ".")


def pct(x):
    return f"{x * 100:.1f} %".replace(".", ",")


def num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def recomanacions(esd):
    plens = [e for e in esd if e["ocupacio"] >= LLINDAR_PLE]
    buits = [e for e in esd if e["ocupacio"] < LLINDAR_BAIX]
    roas_mitja = mean(e["roas"] for e in esd)
    r = []

    if plens:
        noms = ", ".join(f"{e['nom']} ({pct(e['ocupacio'])})" for e in plens)
        r.append(
            f"**Apujar preu o aforament als formats que s'omplen.** {noms} han quedat "
            f"pràcticament plens: la demanda supera l'oferta. Al proper esdeveniment d'aquest tipus, "
            f"prova un preu un 10–15 % més alt (o una franja premium) o un recinte més gran abans "
            f"d'augmentar la publicitat; ara mateix més anuncis no poden vendre més entrades."
        )
    if buits:
        perduts = sum(e["perduts"] for e in buits)
        inv = sum(e["inversio"] for e in buits)
        inv_total = sum(e["inversio"] for e in esd)
        noms = ", ".join(f"{e['nom']} ({pct(e['ocupacio'])}, {eur(e['inversio'])})" for e in buits)
        r.append(
            f"**La publicitat no està omplint els recintes grans.** {noms} s'han quedat per sota del "
            f"{pct(LLINDAR_BAIX)} tot i concentrar {eur(inv)} ({pct(inv / inv_total)} de la inversió total). "
            f"Hi ha {eur(perduts)} en seients buits a preu mitjà. Abans de posar-hi més pressupost, cal "
            f"canviar el *què* (preu, canal, segmentació, data) i no només el *quant*: reduir l'aforament "
            f"venut (tancar graderies) o obrir preus escalonats/early bird."
        )

    pitjor = min(esd, key=lambda e: e["roas"])
    if pitjor["roas"] < 0.75 * roas_mitja:
        r.append(
            f"**Revisar {pitjor['nom']}.** Té el ROAS més baix ({num(pitjor['roas'])}× vs. "
            f"{num(roas_mitja)}× de mitjana) i un cost de {num(pitjor['cpe'], 2)} € per entrada venuda. "
            f"Si es repeteix, retalla'n la inversió o reassigna-la als canals que van funcionar en els "
            f"esdeveniments amb millor retorn."
        )

    rho = correlacio([e["preu"] for e in esd], [e["ocupacio"] for e in esd])
    if rho < -0.5:
        r.append(
            f"**El preu sembla frenar l'ocupació.** Correlació preu–ocupació de {num(rho, 2)} (moderada, amb poques dades): els "
            f"esdeveniments més cars són els que s'omplen menys. Per al proper esdeveniment car, "
            f"planteja un tram d'entrades més assequible per omplir la part alta del recinte."
        )

    millor_cpe = min(esd, key=lambda e: e["cpe"])
    r.append(
        f"**Fixar un objectiu de cost per entrada.** El rang va de {num(millor_cpe['cpe'], 2)} € "
        f"({millor_cpe['nom']}) a {num(max(e['cpe'] for e in esd), 2)} €. Fes servir la mediana "
        f"({num(median(e['cpe'] for e in esd), 2)} €) com a sostre de referència i "
        f"revisa la campanya a mig període de venda si se'n desvia."
    )
    r.append(
        "**Mesurar millor el retorn real.** Aquest ROAS atribueix tots els ingressos a la publicitat. "
        "Per al proper esdeveniment, etiqueta les vendes per canal (UTM, codis promocionals) per saber "
        "quantes entrades s'haurien venut igualment."
    )
    return r


def informe(esd):
    tot_inv = sum(e["inversio"] for e in esd)
    tot_ing = sum(e["ingressos"] for e in esd)
    tot_aff = sum(e["aforament"] for e in esd)
    tot_ven = sum(e["venudes"] for e in esd)
    millor, pitjor = esd[0], esd[-1]

    L = ["# Informe d'esdeveniments", ""]
    L.append(f"Darrers {len(esd)} esdeveniments ({min(e['data'] for e in esd)} – "
             f"{max(e['data'] for e in esd)}).")
    L.append("")
    L.append("## Resum")
    L.append("")
    L.append(f"- Ocupació global: **{pct(tot_ven / tot_aff)}** "
             f"({tot_ven:,} de {tot_aff:,} seients)".replace(",", ".").replace(".", ",", 1))
    L.append(f"- Ingressos per entrades: **{eur(tot_ing)}** amb {eur(tot_inv)} de publicitat "
             f"(ROAS global **{num(tot_ing / tot_inv)}×**)")
    L.append(f"- Millor: **{millor['nom']}** · Pitjor: **{pitjor['nom']}**")
    L.append("")
    L.append("## Rànquing")
    L.append("")
    L.append("| # | Esdeveniment | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | € publi / entrada | Seients buits (€) | Puntuació |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for i, e in enumerate(esd, 1):
        L.append(f"| {i} | {e['nom']} | {e['ciutat']} | {pct(e['ocupacio'])} | {eur(e['ingressos'])} | "
                 f"{eur(e['inversio'])} | {num(e['roas'])}× | {num(e['cpe'], 2)} € | {eur(e['perduts'])} | "
                 f"{num(e['punts'], 0)} |")
    L.append("")
    L.append(f"*Puntuació: {int(PES_OCUPACIO * 100)} % ocupació + {int((1 - PES_OCUPACIO) * 100)} % ROAS, "
             "cadascun relatiu al millor esdeveniment (100 = el millor en tots dos). "
             "ROAS = ingressos d'entrades / inversió en publicitat.*")
    L.append("")
    L.append("## Què canviar per al proper esdeveniment")
    L.append("")
    for i, r in enumerate(recomanacions(esd), 1):
        L.append(f"{i}. {r}")
    L.append("")
    L.append("## Limitacions")
    L.append("")
    L.append(f"- Només {len(esd)} esdeveniments de formats i ciutats diferents: les conclusions són orientatives.")
    L.append("- No hi ha dades de costos de recinte, patrocinis ni vendes per canal, així que no es pot calcular el benefici net.")
    L.append("")
    return "\n".join(L)


def main():
    entrada = sys.argv[1] if len(sys.argv) > 1 else "entrades.csv"
    sortida = sys.argv[2] if len(sys.argv) > 2 else "informe.md"
    esd = puntuar(llegir(entrada))
    with open(sortida, "w", encoding="utf-8") as f:
        f.write(informe(esd))
    print(f"Informe generat a {sortida}")
    for i, e in enumerate(esd, 1):
        print(f"{i}. {e['nom']:<26} ocupació {pct(e['ocupacio']):>7}  ROAS {num(e['roas']):>5}×")


if __name__ == "__main__":
    main()
