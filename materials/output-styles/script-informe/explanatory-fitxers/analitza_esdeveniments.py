#!/usr/bin/env python3
"""Calcula l'ocupació i el retorn de la publicitat (ROAS) de cada esdeveniment
a partir d'entrades.csv i genera informe.md amb el rànquing i recomanacions.

Ús:  python3 analitza_esdeveniments.py [entrades.csv] [informe.md]
Només fa servir la biblioteca estàndard de Python.
"""
import csv
import sys
from datetime import date
from pathlib import Path

# Llindars de les regles de recomanació (ajusta'ls si cal)
OCUPACIO_PLENA = 0.95    # a partir d'aquí, l'aforament s'ha quedat curt
OCUPACIO_BAIXA = 0.70    # per sota, sobren seients
PES_OCUPACIO = 0.5       # pes de l'ocupació a la puntuació; la resta és ROAS


def eur(x: float) -> str:
    """Format europeu: 1.234 €"""
    return f"{x:,.0f} €".replace(",", ".")


def milers(n: float) -> str:
    """Enter amb punt de milers: 20.550"""
    return f"{int(n):,}".replace(",", ".")


def pct(x: float) -> str:
    return f"{x * 100:.1f}".replace(".", ",").removesuffix(",0") + " %"


def num(x: float, dec: int = 1) -> str:
    return f"{x:.{dec}f}".replace(".", ",")


def llegeix(path: Path) -> list[dict]:
    files = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aforament = int(r["aforament"])
            venudes = int(r["entrades_venudes"])
            preu = float(r["preu_mitja_eur"])
            inversio = float(r["inversio_publicitat_eur"])
            if aforament <= 0 or inversio <= 0:
                raise ValueError(f"Aforament o inversió no vàlids a «{r['esdeveniment']}»")
            ingressos = venudes * preu
            files.append({
                **r,
                "aforament": aforament,
                "venudes": venudes,
                "preu": preu,
                "inversio": inversio,
                "ocupacio": venudes / aforament,
                "ingressos": ingressos,
                "roas": ingressos / inversio,
                "cpa": inversio / venudes,                       # cost publicitari per entrada
                "buides": aforament - venudes,
                "ingres_perdut": (aforament - venudes) * preu,   # a preu actual
            })
    return files


def puntua(esdeveniments: list[dict]) -> None:
    """Puntuació 0-100: mitjana ponderada d'ocupació i ROAS normalitzats (min-max)."""
    def norm(clau):
        vals = [e[clau] for e in esdeveniments]
        lo, hi = min(vals), max(vals)
        return {id(e): (e[clau] - lo) / (hi - lo) if hi > lo else 1.0 for e in esdeveniments}

    n_ocu, n_roas = norm("ocupacio"), norm("roas")
    for e in esdeveniments:
        e["puntuacio"] = 100 * (PES_OCUPACIO * n_ocu[id(e)] + (1 - PES_OCUPACIO) * n_roas[id(e)])
    esdeveniments.sort(key=lambda e: e["puntuacio"], reverse=True)


def diagnostic(e: dict, mitjana_roas: float, mitjana_preu: float) -> str:
    """Regla senzilla per esdeveniment: què ha passat i què provaríem."""
    if e["ocupacio"] >= OCUPACIO_PLENA:
        return (f"Gairebé ple ({pct(e['ocupacio'])}): la demanda supera l'oferta. "
                "Provar un recinte més gran o pujar preu en els trams finals.")
    if e["ocupacio"] < OCUPACIO_BAIXA:
        if e["preu"] > mitjana_preu:
            return (f"{milers(e['buides'])} seients buits amb un preu alt ({eur(e['preu'])}). "
                    "Recinte sobredimensionat o preu per sobre del que paga el públic: "
                    "reduir aforament o crear trams de preu més baixos.")
        return (f"{milers(e['buides'])} seients buits tot i un preu baix ({eur(e['preu'])}): "
                "el problema és de demanda o de segmentació, no de preu. "
                "Revisar públic objectiu i canals abans d'invertir més.")
    if e["roas"] < mitjana_roas:
        return "Ocupació acceptable però ROAS per sota de la mitjana: optimitzar campanyes."
    return "Rendiment equilibrat: mantenir l'estratègia."


def genera_informe(esd: list[dict], origen: Path) -> str:
    tot_ingr = sum(e["ingressos"] for e in esd)
    tot_inv = sum(e["inversio"] for e in esd)
    tot_venudes = sum(e["venudes"] for e in esd)
    tot_aforament = sum(e["aforament"] for e in esd)
    roas_global = tot_ingr / tot_inv
    mitjana_preu = sum(e["preu"] for e in esd) / len(esd)

    plens = [e for e in esd if e["ocupacio"] >= OCUPACIO_PLENA]
    buits = [e for e in esd if e["ocupacio"] < OCUPACIO_BAIXA]
    millor_roas = max(esd, key=lambda e: e["roas"])
    pitjor_roas = min(esd, key=lambda e: e["roas"])
    millor_cpa = min(esd, key=lambda e: e["cpa"])

    L = []
    L.append("# Informe d'esdeveniments: ocupació i retorn publicitari\n")
    L.append(f"_Generat el {date.today().isoformat()} a partir de `{origen.name}` "
             f"({len(esd)} esdeveniments)._\n")

    L.append("## Resum\n")
    L.append(f"- **Ocupació global:** {pct(tot_venudes / tot_aforament)} "
             f"({milers(tot_venudes)} de {milers(tot_aforament)} seients)")
    L.append(f"- **Ingressos per entrades:** {eur(tot_ingr)}")
    L.append(f"- **Inversió en publicitat:** {eur(tot_inv)}")
    L.append(f"- **ROAS global:** {num(roas_global)}× (cada euro de publicitat "
             f"s'associa a {num(roas_global)} € en entrades)")
    perdut = sum(e["ingres_perdut"] for e in buits)
    if buits:
        L.append(f"- **Seients buits als esdeveniments amb ocupació < {pct(OCUPACIO_BAIXA)}:** "
                 f"{milers(sum(e['buides'] for e in buits))}, valorats en {eur(perdut)} a preu "
                 "ple (sostre teòric: no tots s'haurien venut)")
    L.append("")

    L.append("## Rànquing\n")
    L.append(f"Puntuació 0–100 = {int(PES_OCUPACIO*100)} % ocupació + "
             f"{int((1-PES_OCUPACIO)*100)} % ROAS, tots dos normalitzats entre el "
             "millor i el pitjor esdeveniment.\n")
    L.append("| # | Esdeveniment | Data | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | Cost publi./entrada | Puntuació |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|")
    for i, e in enumerate(esd, 1):
        L.append(f"| {i} | {e['esdeveniment']} | {e['data']} | {e['ciutat']} | "
                 f"{pct(e['ocupacio'])} | {eur(e['ingressos'])} | {eur(e['inversio'])} | "
                 f"{num(e['roas'])}× | {num(e['cpa'], 2)} € | {num(e['puntuacio'], 0)} |")
    L.append("")

    L.append("## Diagnòstic per esdeveniment\n")
    mitjana_roas = sum(e["roas"] for e in esd) / len(esd)
    for e in esd:
        L.append(f"- **{e['esdeveniment']}** — {diagnostic(e, mitjana_roas, mitjana_preu)}")
    L.append("")

    L.append("## Què hauríem de canviar per al proper esdeveniment\n")
    recs = []
    if buits:
        noms = ", ".join(e["esdeveniment"] for e in buits)
        aforament_ajustat = ", ".join(
            f"{e['esdeveniment']} ≈ {milers(round(e['venudes'] / 0.9, -2))}" for e in buits)
        recs.append(f"**Dimensionar l'aforament a la demanda real.** {noms} van quedar per "
                    f"sota del {pct(OCUPACIO_BAIXA)}. Un recinte pensat per arribar al 90 % "
                    f"amb les vendes obtingudes seria: {aforament_ajustat} seients. "
                    "Menys cost de recinte i més sensació de ple.")
    cars_buits = [e for e in buits if e["preu"] > mitjana_preu]
    if cars_buits:
        recs.append("**Escalonar preus als formats cars.** Els esdeveniments amb preu per sobre "
                    f"de la mitjana ({eur(mitjana_preu)}) són els que més seients deixen buits. "
                    "Provar early bird i una zona de preu reduït en lloc d'un preu únic alt.")
    if plens:
        noms = ", ".join(e["esdeveniment"] for e in plens)
        recs.append(f"**Capturar la demanda sobrant.** {noms} van superar el "
                    f"{pct(OCUPACIO_PLENA)}: probablement s'hi va quedar gent fora. "
                    "Repetir-los amb més aforament o amb preu dinàmic als darrers trams.")
    recs.append(f"**Reassignar pressupost publicitari segons el cost per entrada.** "
                f"Va des de {num(millor_cpa['cpa'], 2)} € ({millor_cpa['esdeveniment']}) fins a "
                f"{num(max(e['cpa'] for e in esd), 2)} €. El ROAS més baix és el de "
                f"{pitjor_roas['esdeveniment']} ({num(pitjor_roas['roas'])}×) i el més alt, "
                f"{millor_roas['esdeveniment']} ({num(millor_roas['roas'])}×). "
                "Abans d'augmentar inversió en un format amb ROAS baix, validar-ne la demanda.")
    recs.append("**Mesurar l'atribució.** El ROAS d'aquest informe atribueix *totes* les vendes "
                "a la publicitat, així que és un límit superior. Per al proper esdeveniment, "
                "fer servir codis promocionals o UTM per canal i registrar les vendes orgàniques.")
    for i, r in enumerate(recs, 1):
        L.append(f"{i}. {r}")
    L.append("")

    L.append("## Metodologia\n")
    L.append("- **Ocupació** = entrades venudes / aforament.")
    L.append("- **Ingressos** = entrades venudes × preu mitjà.")
    L.append("- **ROAS** = ingressos / inversió en publicitat.")
    L.append("- **Cost publicitari per entrada** = inversió / entrades venudes.")
    L.append("- No s'inclouen costos de recinte, producció ni comissions: el ROAS no és benefici.")
    return "\n".join(L) + "\n"


def main() -> None:
    entrada = Path(sys.argv[1] if len(sys.argv) > 1 else "entrades.csv")
    sortida = Path(sys.argv[2] if len(sys.argv) > 2 else "informe.md")
    esd = llegeix(entrada)
    puntua(esd)
    sortida.write_text(genera_informe(esd, entrada), encoding="utf-8")
    print(f"Informe generat: {sortida}  ({len(esd)} esdeveniments)")
    for i, e in enumerate(esd, 1):
        print(f"  {i}. {e['esdeveniment']:<28} ocupació {pct(e['ocupacio']):>8}  "
              f"ROAS {num(e['roas']):>5}×  punts {num(e['puntuacio'], 0):>3}")


if __name__ == "__main__":
    main()
