"""Agro Pedidos local.   Arranque:  python main.py"""
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
for flujo in (sys.stdout, sys.stderr, sys.stdin):
    flujo.reconfigure(encoding="utf-8")

from agente.auditoria import Bitacora
from agente.guardia import poner
from agente.nucleo import Agente
from agente.politica import RAIZ, Politica


def preguntar_al_encargado(resumen):
    print(f"\n   ⏸  APROBACIÓN HUMANA\n   {resumen}")
    return input("   ¿El encargado aprueba? (si / no): ").strip().lower() in ("si", "sí", "s")


def main():
    politica = Politica()
    bitacora = Bitacora()
    print("Agro Pedidos local · cargando el modelo en esta computadora...")
    from agente.modelo import Modelo
    poner(politica, bitacora)                                   # desde aquí, ninguna conexión sale sin permiso
    modelo = Modelo(politica)
    (RAIZ / "salidas").mkdir(exist_ok=True)
    (RAIZ / "salidas" / "agente.pid").write_text(str(os.getpid()))
    bitacora.anotar("arranque", modelo=modelo.ruta.name, dispositivo=modelo.dispositivo,
                    equipo=modelo.nombre_dispositivo, segundos_de_carga=round(modelo.segundos_de_carga, 1))
    print(f"  Modelo:       {modelo.ruta.name}")
    print(f"  Dispositivo:  {modelo.dispositivo} · {modelo.nombre_dispositivo}")
    print(f"  Carga:        {modelo.segundos_de_carga:.1f} s")
    print(f"  Red:          salida bloqueada · sin servidor · proceso {os.getpid()}")
    print("Escribe tu pedido. «salir» termina.\n")
    agente = Agente(modelo, politica, bitacora, preguntar_al_encargado)
    while True:
        try:
            texto = input("Cliente: ")
        except (EOFError, KeyboardInterrupt):
            break
        if texto.strip().lower() == "salir":
            break
        r = agente.atender(texto)
        print(f"Agente: {r['respuesta']}")
        print(f"   ⏱  {r['segundos']} s en total · {r['segundos_modelo']} s del modelo en {modelo.dispositivo} · {r['tokens_por_segundo']} tokens/s\n")
    bitacora.anotar("cierre")
    (RAIZ / "salidas" / "agente.pid").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
