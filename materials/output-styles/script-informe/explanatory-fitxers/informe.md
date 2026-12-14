# Informe d'esdeveniments: ocupació i retorn publicitari

_Generat el 2026-12-14 a partir de `entrades.csv` (6 esdeveniments)._

## Resum

- **Ocupació global:** 74,7 % (20.550 de 27.500 seients)
- **Ingressos per entrades:** 741.920 €
- **Inversió en publicitat:** 38.000 €
- **ROAS global:** 19,5× (cada euro de publicitat s'associa a 19,5 € en entrades)
- **Seients buits als esdeveniments amb ocupació < 70 %:** 6.600, valorats en 288.600 € a preu ple (sostre teòric: no tots s'haurien venut)

## Rànquing

Puntuació 0–100 = 50 % ocupació + 50 % ROAS, tots dos normalitzats entre el millor i el pitjor esdeveniment.

| # | Esdeveniment | Data | Ciutat | Ocupació | Ingressos | Publicitat | ROAS | Cost publi./entrada | Puntuació |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Final Copa Pàdel | 2026-09-14 | Barcelona | 98 % | 148.960 € | 6.000 € | 24,8× | 1,53 € | 100 |
| 2 | Exhibició Esports Urbans | 2026-11-22 | Barcelona | 95 % | 57.000 € | 2.500 € | 22,8× | 0,88 € | 87 |
| 3 | Torneig Futbol Base | 2026-10-18 | Girona | 95,2 % | 28.560 € | 1.500 € | 19,0× | 0,63 € | 72 |
| 4 | Gala Bàsquet | 2026-10-03 | Madrid | 63,1 % | 184.500 € | 9.000 € | 20,5× | 2,20 € | 36 |
| 5 | Concert Mitja Part | 2026-11-01 | València | 65 % | 270.400 € | 15.000 € | 18,0× | 2,88 € | 28 |
| 6 | Clàssic Handbol | 2026-12-06 | Granollers | 60 % | 52.500 € | 4.000 € | 13,1× | 1,90 € | 0 |

## Diagnòstic per esdeveniment

- **Final Copa Pàdel** — Gairebé ple (98 %): la demanda supera l'oferta. Provar un recinte més gran o pujar preu en els trams finals.
- **Exhibició Esports Urbans** — Gairebé ple (95 %): la demanda supera l'oferta. Provar un recinte més gran o pujar preu en els trams finals.
- **Torneig Futbol Base** — Gairebé ple (95,2 %): la demanda supera l'oferta. Provar un recinte més gran o pujar preu en els trams finals.
- **Gala Bàsquet** — 2.400 seients buits amb un preu alt (45 €). Recinte sobredimensionat o preu per sobre del que paga el públic: reduir aforament o crear trams de preu més baixos.
- **Concert Mitja Part** — 2.800 seients buits amb un preu alt (52 €). Recinte sobredimensionat o preu per sobre del que paga el públic: reduir aforament o crear trams de preu més baixos.
- **Clàssic Handbol** — 1.400 seients buits tot i un preu baix (25 €): el problema és de demanda o de segmentació, no de preu. Revisar públic objectiu i canals abans d'invertir més.

## Què hauríem de canviar per al proper esdeveniment

1. **Dimensionar l'aforament a la demanda real.** Gala Bàsquet, Concert Mitja Part, Clàssic Handbol van quedar per sota del 70 %. Un recinte pensat per arribar al 90 % amb les vendes obtingudes seria: Gala Bàsquet ≈ 4.600, Concert Mitja Part ≈ 5.800, Clàssic Handbol ≈ 2.300 seients. Menys cost de recinte i més sensació de ple.
2. **Escalonar preus als formats cars.** Els esdeveniments amb preu per sobre de la mitjana (32 €) són els que més seients deixen buits. Provar early bird i una zona de preu reduït en lloc d'un preu únic alt.
3. **Capturar la demanda sobrant.** Final Copa Pàdel, Exhibició Esports Urbans, Torneig Futbol Base van superar el 95 %: probablement s'hi va quedar gent fora. Repetir-los amb més aforament o amb preu dinàmic als darrers trams.
4. **Reassignar pressupost publicitari segons el cost per entrada.** Va des de 0,63 € (Torneig Futbol Base) fins a 2,88 €. El ROAS més baix és el de Clàssic Handbol (13,1×) i el més alt, Final Copa Pàdel (24,8×). Abans d'augmentar inversió en un format amb ROAS baix, validar-ne la demanda.
5. **Mesurar l'atribució.** El ROAS d'aquest informe atribueix *totes* les vendes a la publicitat, així que és un límit superior. Per al proper esdeveniment, fer servir codis promocionals o UTM per canal i registrar les vendes orgàniques.

## Metodologia

- **Ocupació** = entrades venudes / aforament.
- **Ingressos** = entrades venudes × preu mitjà.
- **ROAS** = ingressos / inversió en publicitat.
- **Cost publicitari per entrada** = inversió / entrades venudes.
- No s'inclouen costos de recinte, producció ni comissions: el ROAS no és benefici.
