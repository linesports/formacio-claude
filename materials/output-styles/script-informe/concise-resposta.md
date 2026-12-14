He creat `analitza_esdeveniments.py` i l'he executat: ha generat `informe.md` a la mateixa carpeta. S'executa amb `python3 analitza_esdeveniments.py [entrades.csv] [informe.md]` i només fa servir la biblioteca estàndard de Python.

Per a cada esdeveniment calcula l'ocupació, els ingressos, el ROAS i el cost de publicitat per entrada venuda:
- **Ocupació:** entrades venudes / aforament.
- **Ingressos:** entrades venudes × preu mitjà.
- **ROAS:** ingressos / inversió en publicitat.

**Rànquing per ROAS:**

| # | Esdeveniment | ROAS | Ocupació |
|--:|---|--:|--:|
| 1 | Final Copa Pàdel | 24,8x | 98 % |
| 2 | Exhibició Esports Urbans | 22,8x | 95 % |
| 3 | Gala Bàsquet | 20,5x | 63 % |
| 4 | Torneig Futbol Base | 19,0x | 95 % |
| 5 | Concert Mitja Part | 18,0x | 65 % |
| 6 | Clàssic Handbol | 13,1x | 60 % |

L'informe també inclou un rànquing per ocupació i aquestes recomanacions per al proper esdeveniment:
- **Repetir el que funciona:** el Pàdel i els Esports Urbans tenen alhora una ocupació alta i un ROAS per sobre de la mitjana (19,5x).
- **Provar preus més alts o un tram VIP** als esdeveniments gairebé exhaurits (Pàdel, Futbol Base i Esports Urbans).
- **Fer recintes més petits o preus per trams** a l'Handbol, la Gala de Bàsquet i el Concert. Entre els tres han deixat 6.600 places buides, unes 289.000 € en entrades no venudes.
- **Redirigir la publicitat del Concert:** cada entrada hi ha costat 2,88 € de publicitat, quan la mitjana és d'1,85 €.
- **Mesurar d'on ve cada venda**, amb enllaços amb UTM o codis de descompte per canal.

Aquest ROAS atribueix totes les vendes a la publicitat, perquè el CSV no diu quines vendes ve de cada canal. Per tant, és una xifra per comparar els esdeveniments entre ells, no el retorn real de cada euro invertit.

Les recomanacions surten de regles fixes, així que es recalculen soles si canvien les dades: es considera ocupació alta a partir del 90 %, ocupació baixa per sota del 70 % i publicitat ineficient quan el cost per entrada supera la mitjana en més d'un 25 %. Aquests llindars estan definits al principi de l'script i es poden canviar.
