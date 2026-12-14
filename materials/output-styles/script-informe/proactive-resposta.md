He creat l'script `informe_esdeveniments.py`, l'he executat i ha generat `informe.md` a la mateixa carpeta que `entrades.csv`. Per tornar-lo a generar quan hi hagi dades noves: `python3 informe_esdeveniments.py`. Només fa servir Python estàndard, no cal instal·lar res.

**Què calcula, per a cada esdeveniment:**
- **Ocupació:** entrades venudes dividides per l'aforament.
- **Ingressos:** entrades venudes per preu mitjà.
- **Retorn de la publicitat:** ingressos dividits per la inversió en publicitat.
- **Cost de publicitat per entrada venuda.**
- **Ingressos que es perden pels seients buits.**

**Rànquing.** L'ordena una puntuació de 0 a 100 que pesa a parts iguals l'ocupació i el retorn de la publicitat, comparats cadascun amb el millor esdeveniment. És un criteri que he triat jo. Si preferiu un altre pes, es canvia a `PES_OCUPACIO`, a dalt de l'script.

| # | Esdeveniment | Ocupació | Retorn (€ per € de publicitat) |
|---|---|---:|---:|
| 1 | Final Copa Pàdel | 98 % | 24,8 |
| 2 | Exhibició Esports Urbans | 95 % | 22,8 |
| 3 | Torneig Futbol Base | 95 % | 19,0 |
| 4 | Gala Bàsquet | 63 % | 20,5 |
| 5 | Concert Mitja Part | 65 % | 18,0 |
| 6 | Clàssic Handbol | 60 % | 13,1 |

**Què canviar per al proper, segons l'informe:**
1. **Apujar el preu un 10–15 % o buscar un recinte més gran** als tres esdeveniments que gairebé s'han exhaurit. Hi ha més demanda que seients, i gastar més en publicitat no hi aporta gaire.
2. **Triar recintes més petits o obrir menys zones** per a bàsquet, concert i handbol. Entre els tres hi ha 288.600 € en seients buits, calculats al preu mitjà. També proposo preus dinàmics si a tres setmanes de l'esdeveniment la venda no arriba al 60 %.
3. **Revisar la publicitat del concert, el bàsquet i l'handbol.** És on cada entrada surt més cara, fins a 2,88 € per entrada al concert. Abans d'invertir-hi més, convé mesurar quins canals porten vendes.
4. **Prendre la Final Copa Pàdel com a model** per a les campanyes.
5. **Registrar d'on ve cada venda.** El retorn de la publicitat de l'informe compta tots els ingressos com si fossin fruit de la publicitat, i per tant el sobreestima. Per això els valors serveixen per comparar esdeveniments entre ells, no com a retorn real.

Els llindars que fan servir aquestes recomanacions (90 % d'ocupació per considerar un esdeveniment gairebé exhaurit i 70 % per considerar-lo fluix) també es poden ajustar a dalt de l'script.
