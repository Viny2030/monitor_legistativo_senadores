"""Tests de causal/mandato.py. Sin red."""
import json

import numpy as np
import pandas as pd
import pytest

from causal import mandato as m


def _padron(nombre, provincia, inicio, fin, partido="P"):
    return {"nombre": nombre, "provincia": provincia, "partido": partido,
            "periodoLegal": {"inicio": inicio, "fin": fin}}


def _acta(id_, dia, votos):
    return {"actaId": id_, "fecha": f"{dia}T12:00:00.000Z", "votos": [{"nombre": n, "voto": v} for n, v in votos]}


def test_armar_panel():
    padron = [_padron("Pérez, Ana", "Salta", "2019-12-10", "2025-12-09"), _padron("Pérez, Ana", "Salta", "2025-12-10", "2031-12-09"),
              _padron("Gómez, Luis", "Chaco", "2021-12-10", "2027-12-09")]
    actas = [_acta("1", "2025-05-01", [("PEREZ, ANA", "ausente"), ("Gómez, Luis", "no emite")]),
             _acta("2", "2025-05-01", [("PEREZ, ANA", "si"), ("Gómez, Luis", "lev.vot.")]),
             _acta("2", "2025-05-01", [("PEREZ, ANA", "ausente")]),           # acta repetida
             _acta("3", "2026-03-01", [("PEREZ, ANA", "no"), ("Nadie, N", "si")]), _acta("4", "2026-03-02", [])]
    d = m.armar_panel(actas, padron).set_index(["provincia", "dia"])
    assert d["ausente"].to_dict() == {("Salta", "2025-05-01"): 50, ("Chaco", "2025-05-01"): 0, ("Salta", "2026-03-01"): 0}
    assert d["vence"].to_dict() == {("Salta", "2025-05-01"): 2025, ("Chaco", "2025-05-01"): 2027, ("Salta", "2026-03-01"): 2031}


def test_apilar_ventana_y_tratados():
    f = lambda dia, clave, vence: {"dia": dia, "clave": clave, "ausente": 0.0, "provincia": clave, "partido": "P", "vence": vence}  # noqa: E731
    d = m.apilar(pd.DataFrame([f("2024-12-09", "A", 2025), f("2024-12-10", "A", 2025), f("2024-12-09", "B", 2027),
                               f("2025-12-09", "B", 2027), f("2024-12-09", "C", 2025),              # C no tiene después
                               f("2023-12-09", "A", 2025), f("2025-12-10", "B", 2027)]))            # fuera de ventana
    assert d[["clave", "dia", "ultimo", "tratado"]].values.tolist() == [
        ["A", "2024-12-09", 0, 0], ["A", "2024-12-10", 1, 1], ["B", "2024-12-09", 0, 0], ["B", "2025-12-09", 1, 0]]


def _senado(efecto=0.0, boicot=0.0, semilla=0):
    """24 provincias x 3 bancas en los tres vencimientos. `boicot`: puntos de
    ausencia de un partido, concentrado en las provincias que vencen, en el último año."""
    azar = np.random.default_rng(semilla)
    filas = []
    for v in m.VENCIMIENTOS:
        for s in range(72):
            prov = s // 3
            vence = v if prov % 3 == (v // 2) % 3 else v + 2
            partido = "X" if azar.random() < (0.7 if vence == v else 0.3) else "Y"
            nivel = azar.uniform(5, 25)
            for k in range(16):
                ultimo = k >= 8
                y = nivel + azar.normal(0, 8) + (efecto if ultimo and vence == v else 0) + (boicot if ultimo and partido == "X" else 0)
                dia = f"{v - 1 if not ultimo or k < 9 else v}-{'0' + str(k % 8 + 1) if k != 8 else '12'}-{15 if k != 8 else 20}"
                filas.append({"dia": dia, "clave": f"{v}s{s}", "ausente": y, "provincia": f"p{prov:02}", "partido": partido, "vence": vence})
    return m.apilar(pd.DataFrame(filas))


def test_recupera_un_efecto_conocido_y_no_inventa():
    assert m.estimar(_senado(12.0))["efecto"] == pytest.approx(12, abs=1.5)
    assert abs(m.estimar(_senado(0.0))["efecto"]) < 1.5


def test_boicot_de_un_bloque_no_pasa_por_efecto():
    d = _senado(boicot=30.0)
    assert m.estimar(d)["efecto"] > 5                                            # engaña a la principal
    assert abs(m.estimar(d, ("senador", "partido_dia"))["efecto"]) < 2            # no al mismo partido


def test_potencia_no_depende_de_quien_vence():
    d = _senado(12.0)
    otro = d.assign(tratado=0.0, vence_ahora=0.0)
    assert m.potencia(d, 50) == m.potencia(otro, 50)


def test_sorteo_centrado_en_cero():
    nulos = m.sorteo(_senado(0.0), 200)
    assert abs(nulos.mean()) < 3 * nulos.std() / np.sqrt(200) + 0.1


def test_cobertura_del_intervalo():
    ok = [a < 12 < b for a, b in (m.estimar(_senado(12.0, semilla=s))["ic95"] for s in range(80))]
    assert np.mean(ok) >= 0.85


def test_dag_declara_todos_los_nodos():
    assert {n for a in m.ARISTAS for n in a} == set(m.NODOS)


def test_resultado_publicado_no_nombra_a_nadie():
    from pathlib import Path
    r = json.loads((Path(__file__).resolve().parents[1] / "data" / "causal" / "mandato.json").read_text(encoding="utf-8"))
    assert not {"clave", "nombre", "senador"} & {k for v in r.values() if isinstance(v, dict) for k in v}


def test_bloque_es_la_ausencia_de_los_demas_del_partido_ese_dia():
    from causal import mandato_grafo as g
    f = lambda c, partido, a: {"dia": "2025-05-01", "clave": c, "partido": partido, "ausente": a}  # noqa: E731
    d = g.agregar_bloque(pd.DataFrame([f("A", "P", 100.0), f("B", "P", 0.0), f("C", "P", 0.0), f("D", "Q", 100.0), f("E", "Q", 0.0)]))
    assert d.set_index("clave")["bloque"].dropna().to_dict() == {"A": 0.0, "B": 50.0, "C": 50.0}   # Q tiene 2: sin dato
