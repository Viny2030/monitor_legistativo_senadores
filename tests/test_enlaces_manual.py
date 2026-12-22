"""El manual no puede enlazar a otro sitio del ecosistema con rutas relativas: en producción dan 404."""
import re
from pathlib import Path

MANUAL = Path(__file__).parent.parent / "dashboard" / "manual_senadores.html"


def test_el_enlace_a_diputados_apunta_a_su_sitio():
    html = MANUAL.read_text(encoding="utf-8")
    enlaces = [h for h in re.findall(r'href="([^"]+)"', html) if "indicadores_diputados" in h]
    assert enlaces == ["https://legislativo.ecosistematransparencia.com.ar/dashboard/indicadores_diputados.html"]
