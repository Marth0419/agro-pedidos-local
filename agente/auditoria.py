"""Bitácora estructurada, solo de añadir. Cada renglón lleva la huella del anterior: si alguien borra o cambia uno, se nota."""
import hashlib
import json
from datetime import datetime

from .politica import RAIZ
from .privacidad import ocultar_en

RUTA = RAIZ / "bitacora" / "auditoria.jsonl"


def _huella(fila):
    return hashlib.sha256(json.dumps(fila, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


class Bitacora:
    def __init__(self, ruta=RUTA, proteger=True):
        self.ruta, self.proteger, self.anterior = ruta, proteger, "inicio"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        if ruta.exists():
            lineas = ruta.read_text(encoding="utf-8").splitlines()
            if lineas:
                self.anterior = json.loads(lineas[-1])["huella"]

    def anotar(self, evento, permitido=True, **datos):
        fila = {"fecha": datetime.now().astimezone().isoformat(timespec="seconds"), "evento": evento,
                "permitido": permitido, **(ocultar_en(datos) if self.proteger else datos), "anterior": self.anterior}
        fila["huella"] = self.anterior = _huella(fila)
        with open(self.ruta, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")


def verificar(ruta=RUTA):
    """Devuelve (renglones, número del primer renglón alterado o None)."""
    anterior, lineas = "inicio", ruta.read_text(encoding="utf-8").splitlines() if ruta.exists() else []
    for i, linea in enumerate(lineas, 1):
        fila = json.loads(linea)
        h = fila.pop("huella")
        if fila["anterior"] != anterior or _huella(fila) != h:
            return len(lineas), i
        anterior = h
    return len(lineas), None
