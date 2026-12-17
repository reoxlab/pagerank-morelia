#!/usr/bin/env python3
"""PageRank en las calles reales de Morelia (Reox Lab).

El algoritmo con el que nació Google, aplicado a intersecciones: una
esquina es importante si muchas calles llegan a ella desde esquinas
importantes. Se calcula por iteración de potencias sobre el grafo vial
dirigido del centro de Morelia (radio de 1 200 m desde la Catedral,
OpenStreetMap), con amortiguamiento 0,85,
y se compara contra el cruce con más calles (grado), que es la respuesta
ingenua.

Al ejecutarse imprime las cifras medidas y las guarda en cifras.json.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import adyacencia, cargar_grafo, haversine_m, subgrafo_radio

AMORTIGUAMIENTO = 0.85
TOLERANCIA = 1e-10
# Lugares de referencia para ubicar el cruce ganador en palabras.
REFERENCIAS = [
    ("la Catedral", 19.7026, -101.1949),
    ("el Acueducto", 19.7006, -101.1853),
    ("Las Tarascas", 19.7028, -101.1870),
    ("el Estadio Morelos", 19.7328, -101.1819),
]


def pagerank(ady, amortiguamiento=AMORTIGUAMIENTO, tolerancia=TOLERANCIA):
    """PageRank por iteración de potencias sobre un grafo dirigido.

    Parámetros: adyacencia dirigida, factor de amortiguamiento y
    tolerancia de convergencia (cambio L1 entre iteraciones).
    Devuelve: (rangos, iteraciones) con rangos {nodo: probabilidad} que
    suma 1; los nodos sin salida reparten su rango entre todos.
    """
    nodos = list(ady)
    n = len(nodos)
    rango = {v: 1.0 / n for v in nodos}
    salidas = {v: [w for w, _ in ady[v]] for v in nodos}
    iteraciones = 0
    while True:
        iteraciones += 1
        sin_salida = sum(rango[v] for v in nodos if not salidas[v])
        base = (1.0 - amortiguamiento) / n \
            + amortiguamiento * sin_salida / n
        nuevo = {v: base for v in nodos}
        for v in nodos:
            if salidas[v]:
                aporte = amortiguamiento * rango[v] / len(salidas[v])
                for w in salidas[v]:
                    nuevo[w] += aporte
        cambio = sum(abs(nuevo[v] - rango[v]) for v in nodos)
        rango = nuevo
        if cambio < tolerancia:
            return rango, iteraciones


def referencia_cercana(nodos, nodo):
    """Lugar conocido más cercano a un nodo, para ubicarlo en palabras.

    Parámetros: nodos del grafo y el nodo a ubicar.
    Devuelve: (nombre, distancia_m) de la referencia más próxima.
    """
    lat, lon = nodos[nodo]
    return min(((nombre, haversine_m(lat, lon, rlat, rlon))
                for nombre, rlat, rlon in REFERENCIAS),
               key=lambda par: par[1])


def medir():
    """Calcula PageRank del centro de Morelia y el cruce con más calles.

    Devuelve: dict con nodos, vista, panel de animación, rangos,
    iteraciones y los cruces ganadores por PageRank y por grado.
    """
    nodos_todos, aristas_todas = cargar_grafo()
    nodos, aristas = subgrafo_radio(nodos_todos, aristas_todas,
                                    19.7026, -101.1949, 1200.0)
    ady = adyacencia(nodos, aristas, dirigida=True)
    rangos, iteraciones = pagerank(ady)
    orden = sorted(rangos, key=lambda v: rangos[v], reverse=True)
    grado = {v: 0 for v in nodos}
    for a, b, _, _ in aristas:
        grado[a] += 1
        grado[b] += 1
    mejor_grado = max(grado, key=lambda v: grado[v])

    # Vista: recuadro que contiene los 400 cruces de mayor rango.
    top = orden[:400]
    puntos = []
    for i, nodo in enumerate(top):
        radio = 16 if i < 10 else 10 if i < 60 else 6
        color = "vino" if i == 0 else "dorado" if i < 60 else "gris"
        puntos.append((nodo, color, radio))
    nombre_ref, dist_ref = referencia_cercana(nodos, orden[0])
    paneles = [{
        "nombre": "PageRank · cruces importantes",
        "segmentos": [],
        "puntos_progresivos": puntos,
        "marcas": [(orden[0], "el cruce n.º 1", "vino", 18)],
        "rutas": [],
        "contador": {"plantilla": "{v} iteraciones hasta converger",
                     "inicio": 0, "fin": iteraciones},
    }]
    return {
        "nodos": nodos, "aristas_vista": aristas,
        "recuadro_ids": top, "paneles": paneles,
        "rangos": rangos, "iteraciones": iteraciones,
        "orden": orden, "grado": grado, "mejor_grado": mejor_grado,
        "referencia": nombre_ref, "dist_referencia_m": dist_ref,
    }


def cifras(medicion):
    """Extrae las cifras publicables de una medición.

    Parámetros: el dict de ``medir``.
    Devuelve: dict JSON-serializable con el cruce ganador, su rango
    contra el promedio, iteraciones y la comparación con el grado.
    """
    rangos, orden = medicion["rangos"], medicion["orden"]
    n = len(rangos)
    ganador = orden[0]
    return {
        "cruces": n,
        "iteraciones": medicion["iteraciones"],
        "rango_ganador": rangos[ganador],
        "veces_promedio": rangos[ganador] * n,
        "referencia_ganador": medicion["referencia"],
        "dist_referencia_m": medicion["dist_referencia_m"],
        "calles_ganador": medicion["grado"][ganador],
        "max_calles": medicion["grado"][medicion["mejor_grado"]],
        "posicion_mas_calles": orden.index(medicion["mejor_grado"]) + 1,
        "top10_veces_promedio": [round(rangos[v] * n, 1)
                                 for v in orden[:10]],
    }


def main():
    """Mide, guarda cifras.json junto a este archivo e imprime el resumen."""
    datos = cifras(medir())
    ruta = Path(__file__).resolve().parent / "cifras.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    print(f"cruces: {datos['cruces']}, iteraciones: {datos['iteraciones']}")
    print(f"ganador: a {datos['dist_referencia_m']:.0f} m de "
          f"{datos['referencia_ganador']}, "
          f"{datos['veces_promedio']:.1f}x el promedio, "
          f"{datos['calles_ganador']} calles")
    print(f"cruce con más calles ({datos['max_calles']}): "
          f"posición {datos['posicion_mas_calles']} en PageRank")


if __name__ == "__main__":
    main()
