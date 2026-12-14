# Formació: l'ecosistema Claude

Presentació interactiva (16:9) per a la formació interna de LINE sobre Claude: equivalències amb ChatGPT/Codex, apps, interfície de Claude Code, personalització, diferències amb Codex i mètode de treball. 63 parades amb una càmera que es mou per un sol espai.

## Com obrir-la

Cal un servidor local (no funciona amb doble clic):

```bash
python3 -m http.server 4173
```

I obrir http://127.0.0.1:4173/

## Tecles

- → / Espai / PageDown: endavant · ← / PageUp: enrere
- ↑ ↓: capítol anterior / següent · Inici / Fi
- O o M: mapa · N: notes del presentador · H: amaga la barra · ?: ajuda
- Cada parada té enllaç propi: `#/spec-vs`, `#/styles`…

## Estructura

- `index.html`: tot el contingut (espais, mock de l'app, illa del mètode)
- `js/stops.js`: les 63 parades (càmera, estat i notes del presentador)
- `js/`, `css/`: motor i estils
- `assets/fonts/`: Inter (llicència OFL)
- `materials/output-styles/`: respostes reals de Claude Code amb cada output style (14/12/2026)

## Notes

- Les sessions i esdeveniments del mock (Copa Pàdel, Gala Bàsquet…) són inventats.
- L'exemple de SPEC.md i AGENTS.md parteix del projecte Nescafé · FGC 25/26 de LINE Core; les rutes de carpeta són d'exemple.
