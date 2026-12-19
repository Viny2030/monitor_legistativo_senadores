"""
causal/mandato.py
¿El último año de mandato aumenta las ausencias en el Senado?
Hipótesis y regla de decisión: docs/CAUSAL_MANDATO_PREREGISTRO.md.

Los resultados son siempre agregados: ningún senador se nombra ni se puntúa.
"""
import numpy as np
import pandas as pd

from core.senadores import mapear_nombres

VENCIMIENTOS = (2017, 2019, 2025)
PROVINCIAS_POR_RENOVACION = 8
MDE_MAXIMO = 10.0       # puntos porcentuales
P_MAXIMO = 0.05
Z95 = 1.96
AUSENTE = {"ausente": 1.0, "si": 0.0, "no": 0.0, "abstencion": 0.0, "no emite": 0.0}

NODOS = {
    "calendario": (True, "Tercio de provincias que renueva en cada fecha"),
    "senador": (True, "Rasgos fijos: provincia, edad, estilo"),
    "dia": (True, "Temario y clima político de cada sesión"),
    "bloque": (True, "Decisión del bloque de no asistir"),
    "ultimo_anio": (True, "Último año de mandato (tratamiento)"),
    "reeleccion": (False, "Si piensa presentarse de nuevo"),
    "campania": (False, "Tiempo dedicado a la campaña en la provincia"),
    "salud": (False, "Salud y licencias"),
    "ausencia": (True, "No estar en la votación (resultado)"),
}
ARISTAS = {
    ("calendario", "ultimo_anio"): "Lo fija la renovación por tercios",
    ("ultimo_anio", "reeleccion"): "Es cuando se define",
    ("ultimo_anio", "campania"): "La campaña cae en ese año",
    ("reeleccion", "campania"): "Solo hace campaña quien se presenta",
    ("reeleccion", "ausencia"): "Quien no sigue pierde el incentivo a asistir",
    ("campania", "ausencia"): "La campaña se hace en la provincia",
    ("senador", "ausencia"): "Distancia a Buenos Aires, hábitos",
    ("senador", "salud"): "Edad",
    ("salud", "ausencia"): "Licencias",
    ("dia", "ausencia"): "Hay sesiones con más interés que otras",
    ("dia", "bloque"): "Los bloques deciden según el temario",
    ("bloque", "ausencia"): "Retirarse o no dar quórum",
}


# ── Datos ────────────────────────────────────────────────────────────────────
def _periodo(p: dict) -> tuple:
    q = p.get("periodoLegal") or {}
    return str(q.get("inicio") or "")[:10], str(q.get("fin") or "")[:10]


def armar_panel(actas: list, padron: list) -> pd.DataFrame:
    """Senador x día: % de votaciones con ausencia, provincia, partido y año en
    que vence el mandato que tenía ese día."""
    filas, vistas = [], set()
    for a in actas:
        dia = str(a.get("fecha") or "")[:10]
        # la API repite actas de un archivo anual en otro
        if not a.get("votos") or not dia or a.get("actaId") in vistas:
            continue
        vistas.add(a.get("actaId"))
        filas += [(dia, v.get("nombre", ""), AUSENTE.get(str(v.get("voto", "")).strip().lower())) for v in a["votos"]]
    d = pd.DataFrame(filas, columns=["dia", "nombre", "ausente"]).dropna(subset=["ausente"])
    d = d.groupby(["dia", "nombre"], as_index=False)["ausente"].mean()
    d["ausente"] *= 100

    mandatos = [(p["nombre"], *_periodo(p), p.get("provincia"), p.get("partido")) for p in padron]
    mandatos = pd.DataFrame(mandatos, columns=["clave", "inicio", "fin", "provincia", "partido"])
    d["clave"] = d["nombre"].map(mapear_nombres(d["nombre"].unique(), list(mandatos["clave"].unique())))
    d = d.merge(mandatos, on="clave")
    d = d[(d["inicio"] <= d["dia"]) & (d["dia"] <= d["fin"])]
    # un reemplazo puede figurar dos veces con el mismo vencimiento
    d = d.sort_values("inicio").drop_duplicates(["dia", "clave"], keep="last")
    d["vence"] = d["fin"].str[:4].astype(int)
    return d.drop(columns=["nombre", "inicio", "fin"])


def apilar(panel: pd.DataFrame) -> pd.DataFrame:
    """Una comparación por vencimiento: año anterior al último contra el último."""
    partes = []
    for v in VENCIMIENTOS:
        desde, corte, hasta = f"{v - 2}-12-10", f"{v - 1}-12-10", f"{v}-12-09"
        p = panel[panel["dia"].between(desde, hasta)].copy()
        p["vencimiento"], p["ultimo"] = v, (p["dia"] >= corte).astype(float)
        ambos = p.groupby("clave")["ultimo"].transform("nunique") == 2
        p = p[ambos]
        p["vence_ahora"] = (p["vence"] == v).astype(float)
        partes.append(p)
    d = pd.concat(partes, ignore_index=True)
    d["senador"] = d["vencimiento"].astype(str) + "|" + d["clave"]
    d["partido_dia"] = d["partido"].fillna("") + "|" + d["dia"]
    d["tratado"] = d["vence_ahora"] * d["ultimo"]
    return d


# ── Estimación ───────────────────────────────────────────────────────────────
def _residuos(v: np.ndarray, grupos: list) -> np.ndarray:
    """Saca los efectos fijos por proyecciones alternadas."""
    for _ in range(1000):
        previo = v
        for g in grupos:
            v = v - (np.bincount(g, weights=v) / np.bincount(g))[g]
        if np.abs(v - previo).max() < 1e-8:
            break
    return v


def estimar(d: pd.DataFrame, fijos=("senador", "dia"), t: str = "tratado") -> dict:
    g = [pd.factorize(d[f])[0] for f in fijos]
    y, x = _residuos(d["ausente"].to_numpy(float), g), _residuos(d[t].to_numpy(float), g)
    sxx = x @ x
    if sxx < 1e-9:
        return {"efecto": None}
    b = x @ y / sxx
    c = pd.factorize(d["provincia"])[0]
    n = c.max() + 1
    ee = np.sqrt((np.bincount(c, weights=x * (y - b * x)) ** 2).sum() * n / (n - 1)) / sxx
    return {"n": len(d), "efecto": float(b), "error_estandar": float(ee),
            "ic95": [float(b - Z95 * ee), float(b + Z95 * ee)]}


def sorteo(d: pd.DataFrame, repeticiones: int = 1000, semilla: int = 42) -> np.ndarray:
    """Efectos que salen al sortear qué provincias vencen. Una provincia que
    vence en 2019 vence también en 2025: se sortean grupos, no fechas sueltas."""
    azar = np.random.default_rng(semilla)
    provincias = np.array(sorted(d["provincia"].unique()))
    grupo_de = {v: (v // 2) % 3 for v in VENCIMIENTOS}  # renovación cada dos años, ciclo de tres
    g = [pd.factorize(d[f])[0] for f in ("senador", "dia")]
    y = _residuos(d["ausente"].to_numpy(float), g)
    grupo_fila = d["vencimiento"].map(grupo_de).to_numpy()
    prov, ultimo = pd.factorize(d["provincia"], sort=True)[0], d["ultimo"].to_numpy(float)
    salida = np.empty(repeticiones)
    for i in range(repeticiones):
        grupos = np.resize(np.repeat([0, 1, 2], PROVINCIAS_POR_RENOVACION), len(provincias))
        azar.shuffle(grupos)
        x = _residuos((grupos[prov] == grupo_fila) * ultimo, g)
        salida[i] = x @ y / (x @ x)
    return salida


def potencia(d: pd.DataFrame, repeticiones: int = 1000) -> dict:
    """Efecto mínimo detectable (80% de potencia, 5%). No usa quién vence de verdad."""
    desvio = float(sorteo(d, repeticiones, semilla=7).std())
    return {"desvio_por_azar": desvio, "minimo_detectable": 2.8 * desvio, "maximo_aceptado": MDE_MAXIMO,
            "alcanza": 2.8 * desvio <= MDE_MAXIMO}


def describir(d: pd.DataFrame) -> dict:
    filas = []
    for v, p in d.groupby("vencimiento"):
        filas.append({"vencimiento": int(v),
                      "dias_antes": int(p.loc[p["ultimo"] == 0, "dia"].nunique()),
                      "dias_ultimo_anio": int(p.loc[p["ultimo"] == 1, "dia"].nunique()),
                      "senadores_que_vencen": int(p.loc[p["vence_ahora"] == 1, "clave"].nunique()),
                      "senadores_comparacion": int(p.loc[p["vence_ahora"] == 0, "clave"].nunique()),
                      "provincias_que_vencen": int(p.loc[p["vence_ahora"] == 1, "provincia"].nunique())})
    return {"senador_dias": len(d), "ausencia_media": float(d["ausente"].mean()), "vencimientos": filas}


def analizar(actas: list, padron: list, repeticiones: int = 1000) -> dict:
    d = apilar(armar_panel(actas, padron))
    r = {
        "dag": {"nodos": [{"id": n, "observado": o, "descripcion": t} for n, (o, t) in NODOS.items()],
                "aristas": [{"origen": a, "destino": b, "motivo": m} for (a, b), m in ARISTAS.items()]},
        "muestra": describir(d), "potencia": potencia(d, repeticiones),
        "medias": {f"{'vencen' if k[0] else 'no_vencen'}_{'ultimo' if k[1] else 'antes'}": float(v)
                   for k, v in d.groupby(["vence_ahora", "ultimo"])["ausente"].mean().items()},
        "efecto": estimar(d), "mismo_partido_y_dia": estimar(d, ("senador", "partido_dia")),
    }
    b = r["efecto"]["efecto"]
    nulos = sorteo(d, repeticiones)
    r["sorteo_p"] = float((1 + (np.abs(nulos) >= abs(b)).sum()) / (1 + repeticiones))
    r["por_vencimiento"] = {str(v): estimar(p) for v, p in d.groupby("vencimiento")}
    r["sin_un_vencimiento"] = _rango(d, "vencimiento")
    r["sin_una_provincia"] = _rango(d, "provincia")
    cumple = {
        "potencia": r["potencia"]["alcanza"], "ic": r["efecto"]["ic95"][0] > 0, "sorteo": r["sorteo_p"] < P_MAXIMO,
        "mismo_partido_y_dia": (r["mismo_partido_y_dia"]["efecto"] or 0) > 0,
        "sin_un_vencimiento": r["sin_un_vencimiento"][0] > 0, "sin_una_provincia": r["sin_una_provincia"][0] > 0,
    }
    r["cumple"] = {k: bool(v) for k, v in cumple.items()}
    r["fallan"] = [k for k, ok in cumple.items() if not ok]
    r["veredicto"] = "no concluyente" if r["fallan"] else "compatible con un efecto causal"
    return r


def _rango(d: pd.DataFrame, columna: str) -> list:
    e = [estimar(d[d[columna] != v])["efecto"] for v in d[columna].unique()]
    e = [x for x in e if x is not None]
    return [min(e), max(e)]
