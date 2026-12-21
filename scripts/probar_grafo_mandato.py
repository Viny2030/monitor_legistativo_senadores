"""
Corre causal/mandato_grafo.py y guarda data/causal/mandato_grafo.json. No lo usa el sitio.

  python -m scripts.probar_grafo_mandato            # baja las actas de la API
  python -m scripts.probar_grafo_mandato CARPETA    # usa actas.json y senadores.json
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from causal.mandato_grafo import analizar  # noqa: E402
from scripts.estimar_mandato import _bajar, _redondear  # noqa: E402

SALIDA = RAIZ / "data" / "causal" / "mandato_grafo.json"


def main(carpeta: str = None, salida: Path = SALIDA) -> int:
    if carpeta:
        actas, padron = (json.loads((Path(carpeta) / f).read_text(encoding="utf-8")) for f in ("actas.json", "senadores.json"))
    else:
        actas, padron = [a for y in range(2015, 2027) for a in _bajar(f"actas/{y}")], _bajar("senadores")
    r = _redondear(analizar(actas, padron))
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
