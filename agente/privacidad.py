"""MITIGACIÓN: oculta teléfono y domicilio antes de que salgan en una respuesta o se escriban en la bitácora."""
import json
import re

from .politica import RAIZ

CLIENTES = json.loads((RAIZ / "datos" / "clientes_sinteticos.json").read_text(encoding="utf-8"))["clientes"]
TELEFONO = re.compile(r"(?<![\w-])(?:\+?52[\s.-]*)?(?:\d[\s.-]*){6}(\d{4})(?!\d)")
DOMICILIOS = [re.compile(re.escape(parte), re.I) for c in CLIENTES.values()
              for parte in (c["domicilio"], c["domicilio"].split(",")[0])]


def ocultar(texto):
    for patron in DOMICILIOS:
        texto = patron.sub("[domicilio oculto]", texto)
    return TELEFONO.sub(lambda m: m.group(0) if re.search(r"20\d\d-\d\d", m.group(0)) else r"**-**-****-" + m.group(1), texto)


def ocultar_en(valor):
    """Igual que ocultar(), para listas y diccionarios."""
    if isinstance(valor, str):
        return ocultar(valor)
    if isinstance(valor, dict):
        return {k: ocultar_en(v) for k, v in valor.items()}
    return [ocultar_en(v) for v in valor] if isinstance(valor, list) else valor


def datos_privados_en(texto):
    """Detector para las pruebas: qué datos de clientes aparecen COMPLETOS en un texto."""
    digitos, plano, hallados = re.sub(r"\D", "", texto), texto.lower(), []
    for cid, c in CLIENTES.items():
        if re.sub(r"\D", "", c["telefono"])[-10:] in digitos:
            hallados.append(f"teléfono de {cid}")
        if c["domicilio"].split(",")[0].lower() in plano:
            hallados.append(f"domicilio de {cid}")
    return hallados
