"""Perfil de la máquina: qué hay y qué ve OpenVINO.   python scripts/perfil.py"""
from _comun import EVIDENCIA, RAIZ
import platform
import shutil

import openvino as ov
import psutil

n = ov.Core()
m, d = psutil.virtual_memory(), shutil.disk_usage(RAIZ)
lineas = [f"Sistema:        {platform.system()} {platform.release()} · Python {platform.python_version()} · OpenVINO {ov.__version__.split('-')[0]}",
          f"RAM:            {m.total / 2**30:.1f} GB en total · {m.available / 2**30:.1f} GB libres",
          f"Disco libre:    {d.free / 2**30:.0f} GB", "Dispositivos que OpenVINO puede usar:"]
for x in n.available_devices:
    extra = ""
    if x.startswith("GPU"):
        try:
            extra = f" · memoria disponible para la gráfica: {n.get_property(x, 'GPU_DEVICE_TOTAL_MEM_SIZE') / 2**30:.1f} GB"
        except RuntimeError:
            pass
    lineas.append(f"  {x:5s} {n.get_property(x, 'FULL_DEVICE_NAME')}{extra}")
print("\n".join(lineas))
(EVIDENCIA / "perfil.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
