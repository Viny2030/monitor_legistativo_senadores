"""
Corre causal/mandato.py y guarda data/causal/mandato.json. No lo usa el sitio.

  python -m scripts.estimar_mandato            # baja las actas de la API
  python -m scripts.estimar_mandato CARPETA    # usa actas.json y senadores.json
"""
import json
import sys
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from causal.mandato import analizar  # noqa: E402

API = "https://api.argentinadatos.com/v1/senado"
SALIDA = RAIZ / "data" / "causal" / "mandato.json"


def _bajar(ruta: str) -> list:
    r = requests.get(f"{API}/{ruta}", headers={"User-Agent": "Mozilla/5.0"}, timeout=90)
    # un año sin datos devuelve un mensaje en lugar de una lista
    datos = r.json() if r.ok else []
    return datos if isinstance(datos, list) else []


def _redondear(o):
    if isinstance(o, dict):
        return {k: _redondear(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_redondear(v) for v in o]
    return float(f"{o:.4g}") if isinstance(o, float) else o


def main(carpeta: str = None, salida: Path = SALIDA) -> int:
    if carpeta:
        actas, padron = (json.loads((Path(carpeta) / f).read_text(encoding="utf-8")) for f in ("actas.json", "senadores.json"))
    else:
        actas, padron = [a for y in range(2015, 2027) for a in _bajar(f"actas/{y}")], _bajar("senadores")
    r = _redondear(analizar(actas, padron))
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in r.items() if k != "dag"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
