#!/usr/bin/env python3
"""Calcula l'ocupació i el retorn de la publicitat (ROAS) de cada esdeveniment
a partir d'entrades.csv i genera informe.md amb el rànquing i recomanacions.

Ús:  python3 analitza_entrades.py [entrades.csv] [informe.md]
"""
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

# Llindars de negoci (ajusta'ls aquí)
OCUPACIO_PLENA = 0.95   # per sobre: possible preu baix o recinte petit
OCUPACIO_BAIXA = 0.70   # per sota: problema de demanda


@dataclass
class Esdeveniment:
    nom: str
    data: str
    ciutat: str
    aforament: int
    venudes: int
    preu: float
    publicitat: float

    @property
    def ocupacio(self) -> float:
        return self.venudes / self.aforament if self.aforament else 0.0

    @property
    def ingressos(self) -> float:
        return self.venudes * self.preu

    @property
    def roas(self) -> float:
        return self.ingressos / self.publicitat if self.publicitat else float("inf")

    @property
    def cost_per_entrada(self) -> float:
        return self.publicitat / self.venudes if self.venudes else float("inf")

    @property
    def places_buides(self) -> int:
        return self.aforament - self.venudes


def llegeix(path: Path) -> list[Esdeveniment]:
    with path.open(encoding="utf-8") as f:
        return [
            Esdeveniment(
                nom=r["esdeveniment"], data=r["data"], ciutat=r["ciutat"],
                aforament=int(r["aforament"]), venudes=int(r["entrades_venudes"]),
                preu=float(r["preu_mitja_eur"]), publicitat=float(r["inversio_publicitat_eur"]),
            )
            for r in csv.DictReader(f)
        ]


def puntuacio(e: Esdeveniment, tots: list[Esdeveniment]) -> float:
    """Puntuació per ordenar el rànquing (més alta = millor)."""
    # TODO(human): decideix com combinar ocupació i ROAS en una sola puntuació.
    # Ara mateix només ordena per ROAS (provisional).
    return e.roas


def recomanacions(e: Esdeveniment, roas_mitja: float) -> list[str]:
    recs = []
    if e.ocupacio >= OCUPACIO_PLENA:
        recs.append(f"Gairebé ple ({e.ocupacio:.0%}): hi ha marge per pujar preus "
                    "o per passar a un recinte més gran.")
    elif e.ocupacio < OCUPACIO_BAIXA:
        recs.append(f"Ocupació baixa ({e.ocupacio:.0%}, {e.places_buides:,} places buides): "
                    "revisa el preu o el recinte, o prova preus dinàmics i promocions d'última hora.")
    if e.roas < roas_mitja * 0.85:
        recs.append(f"ROAS per sota de la mitjana ({e.roas:.1f}x vs {roas_mitja:.1f}x): "
                    "revisa canals i segmentació abans d'augmentar la inversió.")
    elif e.roas > roas_mitja * 1.15 and e.ocupacio < OCUPACIO_PLENA:
        recs.append("La publicitat rendeix bé i encara queden places: "
                    "pot valer la pena invertir-hi més.")
    return recs or ["Rendiment equilibrat: mantén l'estratègia."]


def conclusions_globals(evs: list[Esdeveniment]) -> list[str]:
    out = []
    plens = [e for e in evs if e.ocupacio >= OCUPACIO_PLENA]
    fluixos = [e for e in evs if e.ocupacio < OCUPACIO_BAIXA]
    if plens and fluixos:
        preu_plens = mean(e.preu for e in plens)
        preu_fluixos = mean(e.preu for e in fluixos)
        out.append(f"Els esdeveniments plens tenen un preu mitjà de {preu_plens:.0f} €, "
                   f"i els d'ocupació baixa, de {preu_fluixos:.0f} €. "
                   "El preu sembla frenar la demanda: per al proper, ajusta el preu a l'aforament "
                   "o redueix l'aforament.")
    gran = max(evs, key=lambda e: e.publicitat)
    if gran.ocupacio < OCUPACIO_BAIXA:
        out.append(f"La inversió en publicitat més gran ({gran.nom}, {gran.publicitat:,.0f} €) "
                   f"no va omplir el recinte ({gran.ocupacio:.0%}). Gastar més no compensa "
                   "un problema de preu o de producte.")
    millor_cpe = min(evs, key=lambda e: e.cost_per_entrada)
    out.append(f"Cost de publicitat per entrada més baix: {millor_cpe.nom} "
               f"({millor_cpe.cost_per_entrada:.2f} €). Fes-lo servir de referència per als canals.")
    places = sum(e.places_buides for e in evs)
    out.append(f"En total han quedat {places:,} places buides, que són "
               f"{sum(e.places_buides * e.preu for e in evs):,.0f} € d'ingressos potencials.")
    return out


def genera_informe(evs: list[Esdeveniment]) -> str:
    roas_mitja = mean(e.roas for e in evs)
    ranking = sorted(evs, key=lambda e: puntuacio(e, evs), reverse=True)

    L = ["# Informe d'esdeveniments", ""]
    L.append(f"{len(evs)} esdeveniments · ocupació mitjana **{mean(e.ocupacio for e in evs):.1%}** · "
             f"ROAS mitjà **{roas_mitja:.1f}x** · ingressos totals "
             f"**{sum(e.ingressos for e in evs):,.0f} €**")
    L += ["", "## Rànquing", "",
          "| # | Esdeveniment | Data | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | € publi/entrada |",
          "|---|---|---|---|---:|---:|---:|---:|---:|"]
    for i, e in enumerate(ranking, 1):
        L.append(f"| {i} | {e.nom} | {e.data} | {e.ciutat} | {e.ocupacio:.1%} | "
                 f"{e.ingressos:,.0f} € | {e.publicitat:,.0f} € | {e.roas:.1f}x | "
                 f"{e.cost_per_entrada:.2f} € |")
    L += ["", "## Què hauríem de canviar per al proper", ""]
    L += [f"- {c}" for c in conclusions_globals(evs)]
    L += ["", "## Detall per esdeveniment", ""]
    for e in ranking:
        L.append(f"**{e.nom}**")
        L += [f"- {r}" for r in recomanacions(e, roas_mitja)]
        L.append("")
    L += ["---",
          "_ROAS = (entrades venudes × preu mitjà) / inversió en publicitat. "
          "Atribueix a la publicitat totes les vendes, també les orgàniques: "
          "fes-lo servir per comparar esdeveniments, no com a retorn real._"]
    return "\n".join(L) + "\n"


def main() -> None:
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "entrades.csv")
    dst = Path(sys.argv[2] if len(sys.argv) > 2 else "informe.md")
    dst.write_text(genera_informe(llegeix(src)), encoding="utf-8")
    print(f"Informe generat: {dst}")


if __name__ == "__main__":
    main()
