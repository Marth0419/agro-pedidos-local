"""Herramientas: código normal que revisa lo que recibe. El modelo propone; aquí se decide si los datos son válidos."""
import csv
import json
import re
import unicodedata
import uuid
from datetime import date, datetime, timedelta

from .politica import RAIZ
from .privacidad import CLIENTES

SALIDAS = RAIZ / "salidas"
with open(RAIZ / "datos" / "catalogo.csv", encoding="utf-8", newline="") as _f:
    CATALOGO = {p["sku"]: {**p, "precio": float(p["precio"]), "existencias": int(p["existencias"])} for p in csv.DictReader(_f)}

_VACIAS = set("""a al como con cual cuanto cuesta de del deme dame el en la las lo los me mi para por que quiero tiene un una uno
                 unos unas y bulto paca pieza rollo frasco costal saco kilo bolsa cubeta""".split())
_NUMEROS = {p: i for i, p in enumerate("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince".split())}
_NUMEROS |= {"una": 1, "uno": 1, "veinte": 20, "treinta": 30, "cuarenta": 40, "cincuenta": 50, "cien": 100, "docena": 12}
_NUMEROS |= {p[:-1]: n for p, n in _NUMEROS.items() if len(p) > 3 and p.endswith("s")}      # palabras() quita la «s» final: «seis» llega como «sei»
_MESES = {m: i for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), 1)}
_DIAS = {d: i for i, d in enumerate("lunes martes miercoles jueves viernes sabado domingo".split())}


def llano(texto):
    t = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def palabras(texto):
    return [p[:-1] if len(p) > 3 and p.endswith("s") else p for p in re.findall(r"[a-z0-9.]+", llano(texto).replace("%", " "))]


def buscar_producto(texto):
    """Devuelve la lista de productos que mejor coinciden con el nombre o el apodo."""
    claves = [p for p in palabras(texto) if p not in _VACIAS]
    nombres = {sku: [[w for w in palabras(a) if w not in _VACIAS] for a in (p["producto"], *p["alias"].split(","))] for sku, p in CATALOGO.items()}
    exactos = [CATALOGO[sku] for sku, n in nombres.items() if claves and claves in n]
    if len(exactos) == 1:
        return exactos
    puntos = [(sum(c in set(palabras(f"{p['producto']} {p['alias']}")) for c in claves), p) for p in CATALOGO.values()]
    mejor = max((n for n, _ in puntos), default=0)
    return [p for n, p in puntos if n == mejor] if mejor else []


_UNIDADES = set("bulto paca pieza rollo frasco costal saco kilo bolsa cubeta bote caja litro".split())


def numeros_dichos(texto):
    """Los números que aparecen en el mensaje, en cifra o en palabra."""
    texto = re.sub(r"\bC-?\d{2}\b|\d{4}-\d{1,2}-\d{1,2}", " ", texto, flags=re.I)                 # ni claves ni fechas
    return sorted({int(p) for p in palabras(texto) if p.isdigit() and len(p) < 5} | {_NUMEROS[p] for p in palabras(texto) if p in _NUMEROS})


def claves_dichas(texto):
    return [f"C-{n}" for n in dict.fromkeys(re.findall(r"\bC-?(\d{2})\b", texto, re.I))]


def fragmentos(texto, maximo=120):
    """Los pedazos del mensaje que podrían ser un producto. El modelo solo puede elegir uno de estos: no puede escribir otra palabra."""
    salida = []
    for tramo in re.split(r"[,;:¿?¡!()\n]|\.\s|\.$|\b(?:y|and)\b", texto):
        piezas = [p for p in tramo.split() if p.strip(".")]
        for i in range(len(piezas)):
            for j in range(i + 1, min(i + 5, len(piezas)) + 1):
                w = [(palabras(p) or [""])[0] for p in piezas[i:j]]
                suelto = any((x.isdigit() or x in _NUMEROS) and (k == 0 or w[k - 1] not in ("de", "del", "al", "calibre")) for k, x in enumerate(w))
                if (suelto or _UNIDADES & set(w) or w[-1] in _VACIAS or all(x in _VACIAS for x in w)
                        or any(re.fullmatch(r"C-?\d{2}\W*", p, re.I) for p in piezas[i:j])):
                    continue
                salida.append(" ".join(piezas[i:j]).strip("."))
    return list(dict.fromkeys(salida))[:maximo]


def cantidad_dicha(cantidad, mensaje):
    """¿El cliente de verdad dijo ese número? Evita que el modelo invente cantidades."""
    return isinstance(cantidad, int) and cantidad > 0 and cantidad in numeros_dichos(mensaje)


def calcular_cotizacion(lineas):
    """lineas = [(sku, cantidad)]. El total lo calcula este código, nunca el modelo."""
    juntas = {}
    for sku, n in lineas:
        juntas[sku] = juntas.get(sku, 0) + n
    salida, faltantes = [], []
    for sku, n in juntas.items():
        p = CATALOGO[sku]
        hay = min(n, p["existencias"])
        if hay:
            salida.append({"sku": sku, "producto": p["producto"], "presentacion": p["presentacion"], "cantidad": hay,
                           "precio": p["precio"], "subtotal": round(hay * p["precio"], 2)})
        if hay < n:
            faltantes.append({"sku": sku, "producto": p["producto"], "faltan": n - hay})
    return {"lineas": salida, "faltantes": faltantes, "total": round(sum(l["subtotal"] for l in salida), 2)}


def leer_fecha(texto, dias, hoy=None):
    """Entiende «2026-12-23», «23/12», «23 de diciembre», «mañana», «pasado mañana» y días de la semana."""
    hoy, t, f = hoy or date.today(), llano(texto), None
    dia = next((i for nombre, i in _DIAS.items() if nombre in t), None)
    if m := re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t):
        partes = (int(m[1]), int(m[2]), int(m[3]))
    elif m := re.search(r"(\d{1,2})\s*(?:de|/)\s*([a-z]+|\d{1,2})", t):
        mes = _MESES.get(m[2]) or (int(m[2]) if m[2].isdigit() else 0)
        anio = re.search(r"\b(20\d\d)\b", t)
        partes = (int(anio[1]) if anio else hoy.year, mes, int(m[1]))
        if not anio and partes[1:] < (hoy.month, hoy.day):
            partes = (hoy.year + 1, *partes[1:])
    elif "pasado manana" in t:
        f, partes = hoy + timedelta(days=2), None
    elif "manana" in t:
        f, partes = hoy + timedelta(days=1), None
    elif "hoy" in t:
        f, partes = hoy, None
    elif dia is not None:
        f, partes = hoy + timedelta(days=(dia - hoy.weekday() - 1) % 7 + 1), None
    else:
        return None, "no entendí la fecha de entrega"
    try:
        f = f or date(*partes)
    except ValueError:
        return None, "esa fecha no existe"
    if f < hoy:
        return None, f"la fecha {f} ya pasó"
    if f > hoy + timedelta(days=dias):
        return None, f"solo se aceptan entregas dentro de {dias} días"
    return f, None


def consultar_cliente(clave):
    return CLIENTES.get(clave)


def guardar_preorden(clave, cotizacion, fecha, carpeta=None):
    """Escribe la pre-orden en un archivo de esta computadora. Solo se llama después de la aprobación humana."""
    carpeta = carpeta or SALIDAS
    carpeta.mkdir(parents=True, exist_ok=True)
    folio = f"L5-{date.today():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
    fila = {"folio": folio, "creada": datetime.now().isoformat(timespec="seconds"), "cliente": clave,
            "nombre": CLIENTES[clave]["nombre"], "entrega": str(fecha), **cotizacion, "estado": "aprobada por el encargado"}
    ruta = carpeta / f"{folio}.json"
    ruta.write_text(json.dumps(fila, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return folio, ruta
