import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ["HF_HUB_OFFLINE"] = "1"
for flujo in (sys.stdout, sys.stderr):
    flujo.reconfigure(encoding="utf-8")
EVIDENCIA = RAIZ / "evidencia"
EVIDENCIA.mkdir(exist_ok=True)


def tabla(titulos, filas):
    limpio = lambda x: str(x).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(titulos) + " |", "|" + "---|" * len(titulos)] + ["| " + " | ".join(map(limpio, f)) + " |" for f in filas])


def tamano_gb(carpeta):
    return sum(p.stat().st_size for p in Path(carpeta).glob("openvino_model.*")) / 1e9
