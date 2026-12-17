"""Tests de pagerank-morelia: rangos suman 1 y el ganador supera al promedio.

Se corren con ``python3 -m pytest test_modelo.py`` o directamente con
``python3 test_modelo.py`` (sin pytest) desde esta carpeta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import medir

_MEDICION = None


def medicion():
    """Devuelve la medición compartida, calculándola una sola vez."""
    global _MEDICION
    if _MEDICION is None:
        _MEDICION = medir()
    return _MEDICION

def test_rangos_suman_uno():
    """PageRank es una distribución: los rangos suman 1."""
    m = medicion()
    assert abs(sum(m["rangos"].values()) - 1.0) < 1e-6


def test_ganador_supera_promedio():
    """El cruce n.º 1 supera varias veces el rango promedio."""
    m = medicion()
    n = len(m["rangos"])
    assert m["rangos"][m["orden"][0]] * n > 3


def test_converge_en_pocas_iteraciones():
    """La iteración de potencias converge en decenas de iteraciones."""
    m = medicion()
    assert 5 < m["iteraciones"] < 200

if __name__ == "__main__":
    for nombre, funcion in sorted(globals().items()):
        if nombre.startswith("test_"):
            funcion()
            print(f"OK {nombre}")
    print("todos los tests en verde")
