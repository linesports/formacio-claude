He creat `informe_esdeveniments.py`, l'he executat i ja ha generat `informe.md`. Només fa servir Python estàndard, sense dependències. Per tornar a generar l'informe quan hi hagi dades noves: `python3 informe_esdeveniments.py`.

**Què calcula per a cada esdeveniment**
- **Ocupació:** entrades venudes dividides per l'aforament.
- **Ingressos:** entrades venudes per preu mitjà.
- **Retorn de la publicitat:** ingressos dividits per la inversió en publicitat.
- **Cost de publicitat per entrada venuda.**
- **Diners deixats d'ingressar:** seients buits per preu mitjà.

Per fer un sol rànquing he combinat ocupació i retorn al 50 % cadascun, comparant cada esdeveniment amb el millor. La repartició és decisió meva; si en vols una altra, es canvia a `PES_OCUPACIO`.

**Rànquing**

| # | Esdeveniment | Ocupació | Retorn de la publicitat |
|---|---|---:|---:|
| 1 | Final Copa Pàdel | 98,0 % | 24,8× |
| 2 | Exhibició Esports Urbans | 95,0 % | 22,8× |
| 3 | Torneig Futbol Base | 95,2 % | 19,0× |
| 4 | Gala Bàsquet | 63,1 % | 20,5× |
| 5 | Concert Mitja Part | 65,0 % | 18,0× |
| 6 | Clàssic Handbol | 60,0 % | 13,1× |

**Què canviaria per al proper esdeveniment**
1. **Pujar el preu o buscar un recinte més gran en els formats que s'omplen.** Els tres primers han quedat gairebé plens, així que més publicitat no hi vendria més entrades.
2. **No posar més pressupost als recintes grans sense canviar res més.** Bàsquet, Concert i Handbol s'han quedat per sota del 70 % tot i emportar-se el 74 % de la publicitat. Hi ha uns 289.000 € en seients buits. Proposo preus escalonats, venda anticipada més barata o tancar graderies, i revisar canals i públic dels anuncis.
3. **Retallar o redistribuir la publicitat del Clàssic Handbol.** Té el pitjor retorn, 13,1× davant d'una mitjana de 19,7×.
4. **Preveure entrades més barates en els esdeveniments cars.** Els més cars són els que s'omplen menys, tot i que amb sis esdeveniments la relació és moderada.
5. **Posar un límit de cost de publicitat per entrada venuda**, d'uns 1,72 € (la mediana d'aquests sis), i revisar la campanya a mitja venda si el supera.
6. **Etiquetar les vendes per canal**, amb enllaços de seguiment o codis promocionals, per saber quantes entrades ve realment la publicitat.

**Limitacions**
- El retorn compta com a fruit de la publicitat **tots** els ingressos d'entrades, de manera que és un màxim. No sabem quantes entrades s'haurien venut igualment sense anuncis.
- Sense costos de recinte ni patrocinis, l'informe no pot calcular el benefici net.
- Sis esdeveniments de formats i ciutats diferents són poques dades: les conclusions són orientatives.

Les recomanacions surten de regles del codi, no són text fix. Amb dades noves al CSV, l'informe s'actualitza sol.

Fitxers:
- /private/tmp/claude-501/s/294949047199/scratchpad/styles3/A-default/informe_esdeveniments.py
- /private/tmp/claude-501/s/294949047199/scratchpad/styles3/A-default/informe.md
