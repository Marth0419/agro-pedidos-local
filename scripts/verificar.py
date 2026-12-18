"""Comprueba que el paquete es el que se publicó: compara cada archivo con SHA256SUMS.txt.   python scripts/verificar.py"""
from _comun import RAIZ
import sys

from agente.politica import huella

mal, total = [], 0
for linea in (RAIZ / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
    esperado, nombre = linea.split("  ", 1)
    total, p = total + 1, RAIZ / nombre
    if not p.exists() or huella(p) != esperado:
        mal.append(("falta" if not p.exists() else "cambió", nombre))
for m in mal:
    print("🔴", *m)
print(f"{total - len(mal)} de {total} archivos coinciden con su huella · " + ("🔴 NO usar este paquete" if mal else "🟢 paquete verificado"))
sys.exit(bool(mal))
