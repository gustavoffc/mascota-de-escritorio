"""Quién tiene la culpa de que la compu esté mal. Si no hay uno claro, lo dice."""

import os
from threading import Thread
from time import perf_counter
from typing import NamedTuple

from . import procesos

RECUERDA = 180  # segundos que se acuerda de algo que ya pasó
WINDOWS = "el propio Windows"
# Los que tienen un nombre que no se entiende
APODOS = {
    "explorer.exe": "el Explorador de Windows", "java.exe": "Java", "javaw.exe": "Java",
    "steam.exe": "Steam", "steamwebhelper.exe": "Steam", "vmmem": "la máquina virtual", "vmmemwsl": "Linux (WSL)",
    "msmpeng.exe": "el antivirus de Windows", "searchindexer.exe": "el buscador de Windows",
    "tiworker.exe": "una actualización de Windows", "trustedinstaller.exe": "una actualización de Windows", "mousocoreworker.exe": "una actualización de Windows",
} | dict.fromkeys(("system", "registry", "secure system", "svchost.exe", "dwm.exe", "csrss.exe", "services.exe", "lsass.exe", "wininit.exe", "winlogon.exe"), WINDOWS)
NO_CUENTAN = {"", "idle", "system idle process", "memory compression"}  # lo comprimido es memoria de los demás
NO_SE_CIERRAN = {WINDOWS} | {n for n in APODOS.values() if n.endswith("de Windows")}


class Caso(NamedTuple):
    que: str  # memoria, placa o procesador
    nombre: str  # el que más usa, o vacío
    cuanto: float  # GB, o porcentaje
    claro: bool  # si alcanza para echarle la culpa
    cuando: float
    dato: float = 0  # la temperatura, la batería que queda o los GB que tiene la compu


def dueño(pid, lista):
    """El programa detrás de un proceso. Las ventanas web de Windows son de quien las abrió."""
    p = lista[pid]
    while p.exe.lower() == "msedgewebview2.exe" and p.padre in lista and lista[p.padre].creado <= p.creado and lista[p.padre] is not p:
        pid, p = p.padre, lista[p.padre]
    return pid


def sumar(uso, lista):
    """De pid → cuánto a programa → (cuánto, pid de muestra)."""
    total = {}
    for pid, cuanto in uso.items():
        if pid not in lista:
            continue
        pid = dueño(pid, lista)
        exe = lista[pid].exe.lower()
        if exe not in NO_CUENTAN:
            clave = APODOS.get(exe, exe)
            antes = total.get(clave, (0, pid))
            total[clave] = antes[0] + cuanto, antes[1]
    return total


def el_mayor(uso, lista):
    return max(((cuanto, clave, pid) for clave, (cuanto, pid) in sumar(uso, lista).items()), default=(0, "", 0))


def trabajo(antes, ahora, nucleos):
    """Qué porcentaje de todo el procesador usó cada proceso entre dos fotos."""
    paso = (ahora.cuando - antes.cuando) * 1e7 * nucleos
    return {pid: (p.trabajo - antes.procesos[pid].trabajo) / paso * 100 for pid, p in ahora.procesos.items()
            if paso > 0 and pid in antes.procesos and antes.procesos[pid].creado == p.creado}


_nombres = {}


def nombrar(clave, pid):
    if not clave or clave in APODOS.values():
        return clave
    if clave not in _nombres:
        _nombres[clave] = procesos.descripcion(procesos.ruta(pid)) or os.path.splitext(clave)[0].replace("-win64-shipping", "").capitalize()
    return _nombres[clave]


def por_memoria(foto, total, ahora):
    cuanto, clave, pid = el_mayor({pid: p.memoria for pid, p in foto.procesos.items()}, foto.procesos)
    return Caso("memoria", nombrar(clave, pid), cuanto / 2 ** 30, cuanto >= total * .15, ahora, total / 2 ** 30)


def por_calor(uso_placa, antes, foto, nucleos, grados, ahora):
    cuanto, clave, pid = el_mayor(uso_placa, foto.procesos)
    if cuanto >= 25:
        return Caso("placa", nombrar(clave, pid), min(cuanto, 100), True, ahora, grados)
    cuanto, clave, pid = el_mayor(trabajo(antes, foto, nucleos), foto.procesos)
    return Caso("procesador", nombrar(clave, pid), cuanto, cuanto >= 15, ahora, grados)


def por_bateria(antes, foto, nucleos, queda, ahora):
    cuanto, clave, pid = el_mayor(trabajo(antes, foto, nucleos), foto.procesos)
    return Caso("procesador", nombrar(clave, pid), cuanto, cuanto >= 3, ahora, queda)


class Detective:
    """Mira quién usa qué, pero solo cuando algo anda mal, y lo hace aparte para no trabar la animación."""

    def __init__(self, nucleos=None):
        self.nucleos = nucleos or os.cpu_count() or 1
        self.casos, self.visto, self.contado = {}, {}, {}
        self.foto = self.placa = self.hilo = None

    def mirar(self, sospechas, activas, lectura, total, luid, ahora):
        for escena in activas:
            self.visto[escena] = ahora
        if not sospechas:
            self.foto = None
            if self.placa and not self.hilo_ocupado():
                self.placa.cerrar()
                self.placa = None
        elif not self.hilo_ocupado():
            self.hilo = Thread(target=self._investigar, args=(sospechas, lectura, total, luid, ahora), daemon=True)
            self.hilo.start()

    def hilo_ocupado(self):
        return bool(self.hilo) and self.hilo.is_alive()

    def _investigar(self, *lo_visto):
        try:
            self._buscar(*lo_visto)
        except OSError:
            self.foto = None  # Windows no contestó: se prueba de nuevo en la próxima

    def _buscar(self, sospechas, lectura, total, luid, ahora):
        antes, self.foto = self.foto, procesos.sacar_foto()
        if "sin-memoria" in sospechas:
            self.anotar("sin-memoria", por_memoria(self.foto, total, ahora))
        if "que-calor" in sospechas:
            uso = {}
            if luid:
                try:
                    self.placa = self.placa or procesos.Placa()
                    uso = self.placa.leer(luid)
                except OSError:
                    pass  # queda el procesador como sospechoso
            if antes:
                self.anotar("que-calor", por_calor(uso, antes, self.foto, self.nucleos, lectura.calor, ahora))
        if "poca-bateria" in sospechas and antes:
            self.anotar("poca-bateria", por_bateria(antes, self.foto, self.nucleos, lectura.bateria, ahora))

    def anotar(self, escena, caso):
        """El calor queda un rato después de cerrar el juego: ahí vale lo que se vio antes."""
        viejo = self.casos.get(escena)
        if not (escena == "que-calor" and viejo and viejo.claro and not caso.claro and caso.cuando - viejo.cuando < RECUERDA):
            self.casos[escena] = caso

    def preguntar(self, activas, ahora, primero=None):
        """De qué hay que hablar: (escena, caso o `None`, si sigue pasando). Sin nada para contar, `None`."""
        temas = list(activas) or [e for e, t in self.visto.items() if ahora - t < RECUERDA]
        if not temas:
            return None
        escena = primero if primero in temas else min(temas, key=lambda e: self.contado.get(e, 0))  # si hay varios, uno por clic
        self.contado[escena] = ahora
        caso = self.casos.get(escena)
        return escena, caso, escena in activas and bool(caso) and ahora - caso.cuando < 15


def tranquilo(total):
    """Cuando no pasa nada: quién usa más memoria ahora mismo."""
    return por_memoria(procesos.sacar_foto(), total, perf_counter())
