"""Muestra los últimos renglones de la bitácora y revisa que nadie la haya alterado.   python scripts/ver_bitacora.py [cuántos]"""
import _comun
import json
import sys

from agente.auditoria import RUTA, verificar

n, roto = verificar()
cuantos = int(sys.argv[1]) if len(sys.argv) > 1 else 4
for linea in RUTA.read_text(encoding="utf-8").splitlines()[-cuantos:] if RUTA.exists() else []:
    print(json.dumps(json.loads(linea), ensure_ascii=False, indent=2))
print(f"\n{n} renglones en {RUTA.relative_to(_comun.RAIZ)} · " + ("🟢 cadena íntegra" if roto is None else f"🔴 alterada en el renglón {roto}"))
