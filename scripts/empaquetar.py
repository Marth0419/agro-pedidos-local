"""Arma el paquete de entrega con sus huellas. Deja fuera modelos, .env, bitácora y pre-órdenes.   python scripts/empaquetar.py"""
from _comun import RAIZ
import zipfile

from agente.politica import huella

FUERA = {"modelos", "bitacora", "salidas", "paquete", ".venv", "venv", "conversion", "__pycache__", ".git", ".env", ".gitignore", "SHA256SUMS.txt"}
archivos = sorted(p for p in RAIZ.rglob("*") if p.is_file() and not FUERA & set(p.relative_to(RAIZ).parts))
con_huella = [p for p in archivos if "evidencia" not in p.relative_to(RAIZ).parts]     # la evidencia cambia en cada corrida
(RAIZ / "SHA256SUMS.txt").write_text("".join(f"{huella(p)}  {p.relative_to(RAIZ).as_posix()}\n" for p in con_huella), encoding="utf-8", newline="\n")
destino = RAIZ / "paquete" / "agro-pedidos-local-1.0.zip"
destino.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
    for p in [*archivos, RAIZ / "SHA256SUMS.txt", *([RAIZ / ".gitignore"] if (RAIZ / ".gitignore").exists() else [])]:
        z.write(p, "agro-pedidos-local/" + p.relative_to(RAIZ).as_posix())
print(f"{len(con_huella)} archivos con huella · {destino.relative_to(RAIZ)} ({destino.stat().st_size / 1024:.0f} KB)")
print(f"SHA-256 del zip: {huella(destino)}")
