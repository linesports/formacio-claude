He creat `analitza_entrades.py` i l'he executat: l'`informe.md` ja està generat amb el rànquing i les recomanacions. Només fa servir la biblioteca estàndard de Python. Si el tornes a executar amb `python3 analitza_entrades.py`, l'informe es regenera.

**Què diuen les dades:**
- **El preu és el factor que més pesa.** Els tres esdeveniments plens (pàdel, esports urbans i futbol base) tenien un preu mitjà de 23 €. Els tres que es van quedar al 60–65% tenien un preu mitjà de 41 €.
- **Més publicitat no omple el recinte.** El concert va tenir la inversió més gran (15.000 €) i es va quedar al 65%.
- **El Clàssic Handbol és el més fluix:** té l'ocupació més baixa (60%) i el pitjor retorn de la publicitat (13,1x, quan la mitjana és 19,7x).
- **Hi ha 6.950 places buides,** que serien uns 296.000 € d'ingressos si s'haguessin venut al preu mitjà.

Una limitació: com que el CSV no diu quines vendes van venir de la publicitat, el retorn el calculo amb tots els ingressos de l'esdeveniment. Serveix per comparar esdeveniments entre ells, però infla el retorn real. L'informe ho explica al peu.

`★ Insight ─────────────────────────────────────`
- Els llindars (95% = ple, 70% = baix) estan definits com a constants a dalt de tot del script. Els pots canviar en un sol lloc sense tocar la lògica.
- Ara mateix el rànquing només ordena per retorn de la publicitat. Per això la Gala Bàsquet (63% d'ocupació) queda per davant del Futbol Base (95%), i probablement no és el que voldries.
`─────────────────────────────────────────────────`

● **Learn by Doing**

**Context:** Els càlculs, les recomanacions i l'informe ja funcionen. L'única peça que falta és el criteri per ordenar el rànquing. Ara és provisional (només el retorn de la publicitat), i decideix quin esdeveniment apareix com a "el millor".

**Your Task:** A `analitza_entrades.py`, implementa la funció `puntuacio(e, tots)` on hi ha el `TODO(human)`. Ha de retornar un número: com més alt, més amunt al rànquing. Després torna a executar el script.

**Guidance:** Ocupació i retorn estan en escales diferents (0–1 i ~13–25x). Si els sumes directament, el retorn es menja l'ocupació. Tens algunes opcions:
- **Normalitzar** cada mètrica respecte al màxim de `tots` (per exemple, `e.roas / max(x.roas for x in tots)`) i fer-ne una mitjana ponderada. Hauràs de decidir quin pes dones a "omplir el recinte" i quin a "rendibilitzar la publicitat".
- **Prioritzar els ingressos absoluts** (`e.ingressos`). Així el concert, amb 270k €, puja al primer lloc encara que no s'omplís.
- **Penalitzar les places buides**, per exemple multiplicant el retorn per l'ocupació.

Cada opció dona un rànquing diferent. Tria la que reflecteixi què vols premiar en el proper esdeveniment.
