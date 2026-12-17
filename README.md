# PageRank en Morelia: la esquina más importante del centro — Reox Lab

Vídeo corto de la serie **Algoritmos en Morelia**: PageRank por iteración de potencias (amortiguamiento 0,85) sobre el grafo dirigido del centro de Morelia, comparado contra el cruce con más calles.

## Cifras medidas

- Cruces del centro: **1 279**, 103 iteraciones hasta converger
- Ganador: a **282 m de el Acueducto**, 3,6× el promedio, 3 calles
- Cruce con más calles (5): lugar **32** en PageRank

## Cómo correr

```sh
python3 modelo.py       # mide e imprime las cifras (cifras.json)
python3 test_modelo.py  # tests del modelo
python3 render.py       # vídeo 1080×1920, 45 s (necesita ffmpeg y PIL)
```

El grafo vial (`datos/morelia.json.gz`, 64 115 nodos y 77 782 tramos) se
descargó de OpenStreetMap con `descargar_grafo.py` (Overpass API) y se
reutiliza en toda la serie. La música es el tema propio de Reox Lab
(CC0 1.0), variante «pulso» derivada del slug.

## Datos y licencias

Calles © colaboradores de OpenStreetMap, licencia ODbL.
Código y vídeo: Reox Lab. Simulado con Python.
