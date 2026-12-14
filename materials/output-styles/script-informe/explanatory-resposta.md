He creat l'script `analitza_esdeveniments.py` i l'he executat: ha generat `informe.md` amb el rànquing, un diagnòstic de cada esdeveniment i cinc recomanacions per al proper. Només fa servir Python estàndard, així que no cal instal·lar res:

```
python3 analitza_esdeveniments.py                    # llegeix entrades.csv i escriu informe.md
python3 analitza_esdeveniments.py altres.csv sortida.md
```

**Rànquing** (la puntuació barreja a parts iguals l'ocupació i el retorn de la publicitat, ROAS):

| # | Esdeveniment | Ocupació | ROAS | Cost de publicitat per entrada |
|---|---|---:|---:|---:|
| 1 | Final Copa Pàdel | 98 % | 24,8× | 1,53 € |
| 2 | Exhibició Esports Urbans | 95 % | 22,8× | 0,88 € |
| 3 | Torneig Futbol Base | 95,2 % | 19,0× | 0,63 € |
| 4 | Gala Bàsquet | 63,1 % | 20,5× | 2,20 € |
| 5 | Concert Mitja Part | 65 % | 18,0× | 2,88 € |
| 6 | Clàssic Handbol | 60 % | 13,1× | 1,90 € |

**El que diuen les dades:**
- **Els esdeveniments es reparteixen en dos grups molt clars.** Tres s'han omplert per sobre del 95 % i tres s'han quedat entre el 60 % i el 65 %.
- **Els tres que s'han omplert:** probablement s'hi va quedar gent fora. Per al proper, recomano un recinte més gran o pujar el preu als darrers trams.
- **Bàsquet i Concert:** són els més cars (45 € i 52 €) i els que tenen més aforament. L'informe proposa recintes d'unes 4.600 i 5.800 places, la mida amb què les vendes que van tenir els haurien omplert al 90 %, i diversos trams de preu en lloc d'un de sol.
- **Handbol:** té un preu baix i, tot i així, no s'omple, i és el que menys retorna de la publicitat. El problema és la demanda o el públic al qual s'adreça, no el preu. Recomano revisar-ho abans de posar-hi més diners.

Un avís important: el ROAS dona totes les vendes a la publicitat, inclosa la gent que hauria comprat igualment. Per tant, és un màxim, no el retorn real. Per això l'última recomanació és fer servir codis promocionals o UTM per saber quines vendes venen de la publicitat.

`★ Insight ─────────────────────────────────────`
- **Puntuació normalitzada:** l'ocupació va del 0 % al 100 % i el ROAS sol anar de 13× a 25×. Si se sumessin directament, el ROAS decidiria gairebé tot el rànquing. Per això cada mètrica es converteix en una escala de 0 a 1 entre el pitjor i el millor esdeveniment abans de fer la mitjana. Té un inconvenient: el pitjor sempre surt amb 0 punts, encara que sigui acceptable.
- **Recomanacions amb regles fixes:** les recomanacions no són text escrit a mà. Surten de llindars (95 % i 70 %) i de comparar el preu amb la mitjana. Si canvien les dades del CSV, les conclusions s'actualitzen soles. Els llindars estan al principi de l'script per poder-los ajustar.
- **Format europeu dels números:** substituir les comes per punts a tota la frase espatllava els decimals («74.7 %») i la puntuació del text. Ho vaig detectar en llegir el primer informe i ara cada número es formata pel seu compte amb funcions petites (`milers`, `pct`, `eur`).
`─────────────────────────────────────────────────`

Els fitxers són a `/private/tmp/claude-501/s/294949047199/scratchpad/styles3/A-Explanatory/`:
- analitza_esdeveniments.py
- informe.md
