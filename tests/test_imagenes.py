"""Toda imagen local de las páginas existe dentro de dashboard/, que es lo único que se sirve."""
import re
from pathlib import Path

DASH = (Path(__file__).parent.parent / "dashboard").resolve()


def test_las_imagenes_locales_existen():
    faltan = []
    for p in DASH.glob("*.html"):
        for src in re.findall(r'<img[^>]*?\ssrc="([^"$\'{}]+)"', p.read_text(encoding="utf-8")):
            if src.startswith(("http", "data:")):
                continue
            destino = (DASH / src).resolve()
            if DASH not in destino.parents or not destino.is_file():
                faltan.append(f"{p.name}: {src}")
    assert faltan == []
