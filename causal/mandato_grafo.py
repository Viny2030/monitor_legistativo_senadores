"""
causal/mandato_grafo.py
Prueba contra los datos tres independencias que predice el grafo de causal/mandato.py.
Reglas: docs/CAUSAL_MANDATO_GRAFO_PREREGISTRO.md. No cambia ningun veredicto.
"""
import numpy as np
import pandas as pd

from causal import mandato as m

P_MAXIMO = 0.01
DIFERENCIA_MINIMA = 2.0     # puntos porcentuales
MINIMO_BLOQUE = 3           # senadores del partido ese dia


def agregar_bloque(panel: pd.DataFrame) -> pd.DataFrame:
    """% de ausencia de los demas senadores del partido ese dia (None si hay menos de 3)."""
    p = panel.copy()
    g = p.groupby(["dia", "partido"])["ausente"]
    n, s = g.transform("size"), g.transform("sum")
    p["bloque"] = ((s - p["ausente"]) / (n - 1)).where(n >= MINIMO_BLOQUE)
    return p


def _efecto(d: pd.DataFrame, y: str, x: np.ndarray, fijos: tuple) -> tuple:
    g = [pd.factorize(d[f])[0] for f in fijos]
    yr, xr = m._residuos(d[y].to_numpy(float), g), m._residuos(x, g)
    sxx = xr @ xr
    return (float(xr @ yr / sxx) if sxx > 1e-9 else None), yr, g


def probar(d: pd.DataFrame, y: str, tratado: str, fijos: tuple, repeticiones: int = 1000, semilla: int = 42) -> dict:
    """Efecto de `tratado` ('vence_ahora' o 'tratado') sobre y y p sorteando que provincias vencen."""
    d = d.dropna(subset=[y])
    b, yr, g = _efecto(d, y, d[tratado].to_numpy(float), fijos)
    if b is None:
        return {"n": len(d), "efecto": None, "contradicho": False}
    azar = np.random.default_rng(semilla)
    provincias = np.array(sorted(d["provincia"].unique()))
    prov = pd.factorize(d["provincia"], sort=True)[0]
    grupo_fila = d["vencimiento"].map({v: (v // 2) % 3 for v in m.VENCIMIENTOS}).to_numpy()
    factor = d["ultimo"].to_numpy(float) if tratado == "tratado" else np.ones(len(d))
    nulos = np.empty(repeticiones)
    for i in range(repeticiones):
        grupos = np.resize(np.repeat([0, 1, 2], m.PROVINCIAS_POR_RENOVACION), len(provincias))
        azar.shuffle(grupos)
        xr = m._residuos((grupos[prov] == grupo_fila) * factor, g)
        nulos[i] = xr @ yr / (xr @ xr)
    p = float((1 + (np.abs(nulos) >= abs(b)).sum()) / (1 + repeticiones))
    return {"n": len(d), "efecto": b, "p": p, "contradicho": bool(p < P_MAXIMO and abs(b) >= DIFERENCIA_MINIMA)}


def analizar(actas: list, padron: list, repeticiones: int = 1000) -> dict:
    d = m.apilar(agregar_bloque(m.armar_panel(actas, padron)))
    antes = d[d["ultimo"] == 0]
    pruebas = {
        "P1_calendario_y_ausencia": probar(antes, "ausente", "vence_ahora", ("dia",), repeticiones),
        "P2_calendario_y_bloque": probar(antes, "bloque", "vence_ahora", ("dia",), repeticiones),
        "P3_bloque_y_ultimo_anio": probar(d, "bloque", "tratado", ("senador", "dia"), repeticiones),
    }
    return {"pruebas": pruebas, "contradichas": sum(v["contradicho"] for v in pruebas.values()),
            "muestra": m.describir(d)}
