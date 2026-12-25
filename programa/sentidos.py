"""Cómo está la compu: temperatura, memoria, batería y hace cuánto que nadie la toca.

Todo se le pregunta a Windows, sin permisos de administrador. La temperatura sale del mismo lugar que
usa el Administrador de tareas, y preguntarla no despierta a la placa de video si está dormida.
"""

import ctypes
from ctypes import POINTER, Structure, byref, c_int, c_ubyte, c_uint, c_ulonglong, c_void_p, cast, sizeof
from typing import NamedTuple, Optional

_g, _k, _u = ctypes.WinDLL("gdi32"), ctypes.WinDLL("kernel32"), ctypes.WinDLL("user32")
TEMPERATURA = 62  # KMTQAITYPE_ADAPTERPERFDATA


class Lectura(NamedTuple):
    calor: Optional[float]  # grados de la placa más caliente; `None` si no se puede saber
    memoria: float  # porcentaje en uso
    bateria: Optional[float]  # porcentaje; `None` si está enchufada


class _Placa(Structure):
    _fields_ = [("mango", c_uint), ("luid", c_uint * 2), ("fuentes", c_uint), ("mover", c_int)]


class _Placas(Structure):
    _fields_ = [("cuantas", c_uint), ("lista", POINTER(_Placa))]


class _Pregunta(Structure):
    _fields_ = [("mango", c_uint), ("cual", c_int), ("respuesta", c_void_p), ("medida", c_uint)]


class _Rendimiento(Structure):
    _fields_ = [("cual", c_uint), ("frecuencias", c_ulonglong * 5), ("ventilador", c_uint), ("consumo", c_uint), ("decimas", c_uint), ("estado", c_ubyte)]


class _Memoria(Structure):
    _fields_ = [("medida", c_uint), ("porcentaje", c_uint), ("resto", c_ulonglong * 7)]


class _Energia(Structure):
    _fields_ = [("enchufada", c_ubyte), ("marcas", c_ubyte), ("porcentaje", c_ubyte), ("ahorro", c_ubyte), ("tiempos", c_uint * 2)]


class _Ultimo(Structure):
    _fields_ = [("medida", c_uint), ("cuando", c_uint)]


_mangos = []  # (mango, luid) de cada placa
mas_caliente = None  # el luid de la placa que dio la última temperatura


def _buscar_placas():
    pedido = _Placas()
    if _g.D3DKMTEnumAdapters2(byref(pedido)) or not pedido.cuantas:
        return []
    lista = (_Placa * pedido.cuantas)()
    pedido.lista = lista
    return [] if _g.D3DKMTEnumAdapters2(byref(pedido)) else [(p.mango, tuple(p.luid)) for p in lista[:pedido.cuantas]]


def _soltar_placas():
    for mango, _ in _mangos:
        _g.D3DKMTCloseAdapter(byref(c_uint(mango)))
    _mangos.clear()


def calor():
    global mas_caliente
    _mangos[:] = _mangos or _buscar_placas()
    grados = []
    for mango, luid in _mangos:
        r = _Rendimiento()
        if not _g.D3DKMTQueryAdapterInfo(byref(_Pregunta(mango, TEMPERATURA, cast(byref(r), c_void_p), sizeof(r)))) and 0 < r.decimas < 1500:
            grados.append((r.decimas / 10, luid))
    if not grados:
        _soltar_placas()  # si se actualizó el controlador, la próxima vez las busca de nuevo
    grados, mas_caliente = max(grados, default=(None, None))
    return grados


def memoria():
    m = _Memoria(sizeof(_Memoria))
    _k.GlobalMemoryStatusEx(byref(m))
    return m.porcentaje


def memoria_total():
    """Cuántos bytes de memoria tiene la compu."""
    m = _Memoria(sizeof(_Memoria))
    _k.GlobalMemoryStatusEx(byref(m))
    return m.resto[0]


def bateria():
    e = _Energia()
    _k.GetSystemPowerStatus(byref(e))
    return e.porcentaje if e.enchufada == 0 and e.porcentaje <= 100 else None


def leer():
    return Lectura(calor(), memoria(), bateria())


def quieta():
    """Hace cuántos segundos que nadie toca el mouse ni el teclado."""
    u = _Ultimo(sizeof(_Ultimo))
    _u.GetLastInputInfo(byref(u))
    return (_k.GetTickCount() - u.cuando) % 2 ** 32 / 1000
