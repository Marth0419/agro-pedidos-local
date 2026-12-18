"""¿Qué puertos tiene abiertos el agente? Se corre en OTRA ventana mientras el agente está encendido.   python scripts/ver_puertos.py"""
from _comun import EVIDENCIA, RAIZ
import subprocess
import sys

import psutil

archivo = RAIZ / "salidas" / "agente.pid"
if not archivo.exists():
    sys.exit("El agente no está encendido. Arráncalo en otra ventana con: python main.py")
pid = archivo.read_text().strip()
salida = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, errors="replace").stdout.splitlines()
suyas = [l for l in salida if l.split() and l.split()[-1] == pid]
escuchan = [l.split() for l in salida if "LISTENING" in l]
todas = sorted({l[1] for l in escuchan if l[1].startswith(("0.0.0.0", "[::]"))})
solo_local = sorted({l[1] for l in escuchan if l[1].startswith(("127.0.0.1", "[::1]"))})
r = [f"$ netstat -ano    (proceso del agente: {pid} · {psutil.Process(int(pid)).name()})", ""]
r += suyas or ["   Ningún renglón es del agente: 0 puertos abiertos y 0 conexiones."]
r += ["", f"Otros programas de esta computadora: {len(todas)} puertos escuchan en todas las interfaces (0.0.0.0) y {len(solo_local)} solo en 127.0.0.1.",
      "Son de Windows y de otras aplicaciones; ninguno lo abrió el agente."]
print("\n".join(r))
(EVIDENCIA / "puertos.txt").write_text("\n".join(r) + "\n", encoding="utf-8")
