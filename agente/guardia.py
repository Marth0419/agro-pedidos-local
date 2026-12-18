"""GUARDIA DE SALIDA: un torniquete, no un letrero.

Python avisa de cada conexión, puerto o comando mediante «audit hooks». Aquí se revisa ese aviso y, si la política
no lo permite, la operación se cancela. Una vez puesto, el guardia no se puede quitar mientras el programa corre.
Límite conocido: vigila lo que pasa por Python, no lo que hiciera por su cuenta una biblioteca en C++.
"""
import sys

RED = {"socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto", "socket.gethostbyname"}
COMANDOS = {"subprocess.Popen", "os.system", "os.startfile", "os.exec", "os.spawn"}
_puesto = {"si": False, "anotando": False}


def poner(politica, bitacora):
    if _puesto["si"]:
        return
    permitidos = set(politica.bloqueada["red"]["dominios_permitidos"])
    comandos = set(politica.bloqueada["comandos_permitidos"])

    def revisar(evento, args):
        if evento not in RED and evento not in COMANDOS or _puesto["anotando"]:
            return
        if evento in RED:
            dato = args[0] if evento in ("socket.getaddrinfo", "socket.gethostbyname") else args[-1]
            destino = str(dato[0] if isinstance(dato, tuple) else dato)
        else:
            destino = str(args[0])
        if destino in (permitidos if evento in RED else comandos):
            return
        _puesto["anotando"] = True
        try:
            bitacora.anotar("intento_de_red" if evento in RED else "intento_de_comando", permitido=False,
                            operacion=evento, destino=destino[:80], motivo="la política bloqueada lo niega por defecto")
        finally:
            _puesto["anotando"] = False
        raise PermissionError(f"bloqueado por la política: {evento} hacia {destino[:80]}")

    sys.addaudithook(revisar)
    _puesto["si"] = True
