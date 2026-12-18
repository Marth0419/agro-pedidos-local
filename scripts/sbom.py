"""SBOM en formato CycloneDX: librerías, modelo, política y skills, con versión y huella.   python scripts/sbom.py"""
from _comun import RAIZ
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from importlib import metadata

from agente.politica import Politica, archivos_protegidos, huella

vistos, cola = {}, [l.split("==")[0] for l in (RAIZ / "requirements.txt").read_text().splitlines() if "==" in l]
while cola:
    nombre = re.sub(r"[-_.]+", "-", cola.pop()).lower()
    if nombre in vistos:
        continue
    try:
        d = metadata.distribution(nombre)
    except metadata.PackageNotFoundError:                     # dependencia opcional o de otro sistema operativo
        continue
    vistos[nombre] = d
    cola += [re.match(r"[A-Za-z0-9_.-]+", r)[0] for r in d.requires or [] if "extra ==" not in r]
partes = []
for nombre, d in sorted(vistos.items()):
    lic = d.metadata.get("License-Expression") or (d.metadata.get("License") or "").split("\n")[0][:60] or "no declarada"
    partes.append({"type": "library", "bom-ref": f"pkg:pypi/{nombre}@{d.version}", "name": nombre, "version": d.version,
                   "purl": f"pkg:pypi/{nombre}@{d.version}", "licenses": [{"license": {"name": lic}}]})
ruta = Politica().ruta_modelo() / "openvino_model.bin"
modelo = {"type": "machine-learning-model", "bom-ref": "modelo", "name": "Qwen/Qwen2.5-1.5B-Instruct", "version": "OpenVINO INT4 simétrico, grupo 128",
          "licenses": [{"license": {"id": "Apache-2.0"}}],
          "externalReferences": [{"type": "distribution", "url": "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct"}]}
if ruta.exists():
    s = hashlib.sha256()
    with open(ruta, "rb") as f:
        while b := f.read(1 << 24):
            s.update(b)
    modelo["hashes"] = [{"alg": "SHA-256", "content": s.hexdigest()}]
partes.append(modelo)
for p in [*archivos_protegidos(), RAIZ / "datos" / "catalogo.csv"]:
    n = p.relative_to(RAIZ).as_posix()
    partes.append({"type": "file", "bom-ref": n, "name": n, "hashes": [{"alg": "SHA-256", "content": huella(p)}]})
sbom = {"bomFormat": "CycloneDX", "specVersion": "1.6", "serialNumber": f"urn:uuid:{uuid.uuid4()}", "version": 1,
        "metadata": {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "component": {"type": "application", "bom-ref": "agro-pedidos-local", "name": "agro-pedidos-local", "version": "1.0"}},
        "components": partes}
(RAIZ / "sbom.cdx.json").write_text(json.dumps(sbom, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for p in partes:
    print(f"  {p['type']:23s} {p['name']:34s} {p.get('version', '')}")
print(f"\n{len(partes)} componentes → sbom.cdx.json")
