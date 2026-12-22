"""El manual en inglés tiene las mismas secciones, filas y cifras que el español."""
import re
from pathlib import Path

DASH = Path(__file__).parent.parent / "dashboard"
SECCIONES = ["intro", "navegacion", "indicadores", "diferencias", "actualizar", "limitaciones", "glosario", "contacto"]


def seccion(html, ident):
    ini = html.index(f'id="{ident}">')
    m = re.compile(r'<!-- |<div id="|<footer>').search(html, ini)
    return html[ini:m.start()]


def cifras(texto):
    texto = re.sub(r"<[^>]+>", " ", texto)
    return sorted(re.sub(r"[.,]", "", n) for n in re.findall(r"\d+(?:[.,]\d+)*", texto))


def test_mismas_secciones_filas_y_cifras():
    es = (DASH / "manual_senadores.html").read_text(encoding="utf-8")
    en = (DASH / "manual_senadores_en.html").read_text(encoding="utf-8")
    assert '<html lang="en">' in en
    for s in SECCIONES:
        a, b = seccion(es, s), seccion(en, s)
        for marca in ("<tr", 'class="step"', 'class="glos-item"'):
            assert a.count(marca) == b.count(marca), f"{s}: {marca}"
        assert cifras(a) == cifras(b), s
    for s in ("red-votos-en", "funcionamiento-en", "relaciones-en"):
        assert f'id="{s}"' in en


def test_los_dos_manuales_se_enlazan_entre_si_y_el_grafo_usa_el_ingles():
    es = (DASH / "manual_senadores.html").read_text(encoding="utf-8")
    en = (DASH / "manual_senadores_en.html").read_text(encoding="utf-8")
    assert 'href="manual_senadores_en.html"' in es and 'href="manual_senadores.html"' in en
    assert "manual_senadores_en.html#red-votos-en" in (DASH / "red_votos.html").read_text(encoding="utf-8")
