"""Política como configuración: lo bloqueado se verifica con una huella; lo ajustable se valida por rango."""
import hashlib
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DISPOSITIVOS = ("GPU", "NPU", "CPU")


def huella(ruta):
    """SHA-256 del archivo. Ignora el tipo de salto de línea, para que Windows y Linux den la misma huella."""
    datos = Path(ruta).read_bytes()
    return hashlib.sha256(datos if b"\0" in datos else datos.replace(b"\r\n", b"\n")).hexdigest()


def archivos_protegidos():
    return [RAIZ / "politica" / "bloqueada.json", *sorted((RAIZ / "skills").glob("*/SKILL.md"))]


def sellar():
    """Aprueba la versión actual de la política y de las skills. Lo corre una persona, nunca el agente."""
    sello = {p.relative_to(RAIZ).as_posix(): huella(p) for p in archivos_protegidos()}
    (RAIZ / "politica" / "huellas.json").write_text(json.dumps(sello, indent=2) + "\n", encoding="utf-8")
    return sello


def _env():
    """Lee .env si existe. Solo acepta las dos variables que este agente usa."""
    valores, ruta = {}, RAIZ / ".env"
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                valores[k.strip()] = v.strip().strip('"')
    return {k: os.environ.get(k) or valores.get(k) for k in ("AGRO_MODELO", "AGRO_DISPOSITIVO")}


class Politica:
    def __init__(self):
        sello = json.loads((RAIZ / "politica" / "huellas.json").read_text(encoding="utf-8"))
        for p in archivos_protegidos():
            nombre = p.relative_to(RAIZ).as_posix()
            if sello.get(nombre) != huella(p):
                raise SystemExit(f"🔴 {nombre} cambió o no está aprobado. El agente no arranca.\n"
                                 "   Si el cambio es legítimo, una persona lo revisa y corre: python sellar.py")
        self.bloqueada = json.loads((RAIZ / "politica" / "bloqueada.json").read_text(encoding="utf-8"))
        a = json.loads((RAIZ / "politica" / "ajustable.json").read_text(encoding="utf-8"))
        e = _env()
        self.modelo = e["AGRO_MODELO"] or a["modelo"]
        self.dispositivo = (e["AGRO_DISPOSITIVO"] or a["dispositivo"]).upper()
        self.max_tokens, self.dias = a["max_tokens"], a["dias_maximos_de_entrega"]
        if self.dispositivo not in DISPOSITIVOS:
            raise SystemExit(f"🔴 dispositivo fuera de rango: {self.dispositivo}. Usa {', '.join(DISPOSITIVOS)}.")
        if not (isinstance(self.max_tokens, int) and 50 <= self.max_tokens <= 400):
            raise SystemExit("🔴 max_tokens fuera de rango: usa de 50 a 400.")
        if not (isinstance(self.dias, int) and 1 <= self.dias <= 90):
            raise SystemExit("🔴 dias_maximos_de_entrega fuera de rango: usa de 1 a 90.")
        self.ocultar = self.bloqueada["ocultar_datos_personales"]
        self.limites = self.bloqueada["limites"]

    def ruta_modelo(self):
        p = Path(self.modelo)
        return p if p.is_absolute() else RAIZ / p
