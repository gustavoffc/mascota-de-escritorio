"""Mira el escritorio: monitores, bordes de ventanas donde pararse y si hay algo a pantalla completa."""

import ctypes
import os
from ctypes import POINTER, Structure, byref, c_int, c_uint, c_void_p, sizeof
from ctypes.wintypes import BOOL, DWORD, HMONITOR, HWND, LPARAM, LPWSTR, POINT, RECT

from .cuerpo import ALTO, Mundo, Piso

ANCHO_MINIMO = 90  # una ventana más chica no sirve para pararse
NO_ES_VENTANA = 0x80 | 0x20 | 0x08000000  # las capas que ponen algunos programas encima de todo
CON_TITULO = 0x00C00000
MARCO, ESCONDIDA = 9, 14  # lo que se le pregunta a DWM

u = ctypes.WinDLL("user32", use_last_error=True)
_dwm, _shcore = ctypes.WinDLL("dwmapi"), ctypes.WinDLL("shcore")


class InfoMonitor(Structure):
    _fields_ = [("medida", DWORD), ("todo", RECT), ("trabajo", RECT), ("marcas", DWORD)]


CADA_VENTANA = ctypes.WINFUNCTYPE(BOOL, HWND, LPARAM)
CADA_MONITOR = ctypes.WINFUNCTYPE(BOOL, HMONITOR, c_void_p, POINTER(RECT), LPARAM)
u.EnumWindows.argtypes = CADA_VENTANA, LPARAM
u.EnumDisplayMonitors.argtypes = c_void_p, c_void_p, CADA_MONITOR, LPARAM
u.GetMonitorInfoW.argtypes = HMONITOR, POINTER(InfoMonitor)
u.MonitorFromPoint.argtypes, u.MonitorFromPoint.restype = (POINT, DWORD), HMONITOR
u.MonitorFromWindow.argtypes, u.MonitorFromWindow.restype = (HWND, DWORD), HMONITOR
u.GetForegroundWindow.restype = HWND
u.GetClassNameW.argtypes = HWND, LPWSTR, c_int
u.GetWindowLongW.argtypes = HWND, c_int
u.GetWindowThreadProcessId.argtypes = HWND, POINTER(DWORD)
for f in (u.IsWindowVisible, u.IsIconic, u.GetWindowTextLengthW):
    f.argtypes = (HWND,)
_dwm.DwmGetWindowAttribute.argtypes = HWND, DWORD, c_void_p, DWORD
_shcore.GetDpiForMonitor.argtypes = HMONITOR, c_int, POINTER(c_uint), POINTER(c_uint)


def _caja(r):
    return r.left, r.top, r.right, r.bottom


def borde_visible(ventana, adelante):
    """Las partes del borde de arriba que no están tapadas por ventanas de más adelante."""
    izquierda, arriba, derecha, _ = ventana
    tramos = [(izquierda, derecha)]
    for i, t, d, b in adelante:
        if t <= arriba < b:  # lo tapa si lo cruza, no si apenas lo toca desde arriba
            tramos = [(x, y) for a, z in tramos for x, y in {(a, min(z, i)), (max(a, d), z)} if x < y]
    return sorted(Piso(arriba, a, b) for a, b in tramos if b - a >= ANCHO_MINIMO)


def armar(areas, ventanas, escala):
    """El mundo con los monitores (sin la barra de tareas) y las ventanas, de adelante hacia atrás."""
    areas = areas or [(0, 0, 800, 600)]
    pisos = []
    for n, v in enumerate(ventanas):
        # Arriba de una ventana maximizada no entra nadie
        if any(v[1] >= t + ALTO * escala * .6 and v[1] < b and v[0] < d and v[2] > i for i, t, d, b in areas):
            pisos += borde_visible(v, ventanas[:n])
    pisos += [Piso(b, i, d) for i, _, d, b in areas]
    return Mundo(pisos, min(a[0] for a in areas), max(a[2] for a in areas), min(a[1] for a in areas), max(a[3] for a in areas))


def _info(monitor):
    info = InfoMonitor(sizeof(InfoMonitor))
    return info if u.GetMonitorInfoW(monitor, byref(info)) else None


def areas_de_trabajo():
    lista = []

    @CADA_MONITOR
    def anotar(monitor, *_):
        info = _info(monitor)
        if info:
            lista.append(_caja(info.trabajo))
        return True
    u.EnumDisplayMonitors(None, None, anotar, 0)
    return lista


def _marco(ventana):
    r = RECT()
    return None if _dwm.DwmGetWindowAttribute(ventana, MARCO, byref(r), sizeof(r)) else _caja(r)


def _es_escritorio(ventana):
    clase = ctypes.create_unicode_buffer(32)
    u.GetClassNameW(ventana, clase, 32)
    return clase.value in ("Progman", "WorkerW")


def _sirve(ventana):
    if not u.IsWindowVisible(ventana) or u.IsIconic(ventana) or not u.GetWindowTextLengthW(ventana):
        return False
    if u.GetWindowLongW(ventana, -20) & NO_ES_VENTANA:
        return False
    proceso, escondida = DWORD(), DWORD()
    u.GetWindowThreadProcessId(ventana, byref(proceso))
    if proceso.value == os.getpid() or _es_escritorio(ventana):
        return False
    # Las aplicaciones suspendidas y las de otros escritorios virtuales figuran como visibles
    _dwm.DwmGetWindowAttribute(ventana, ESCONDIDA, byref(escondida), 4)
    return not escondida.value


_vistas = []


@CADA_VENTANA
def _anotar(ventana, _):
    _vistas.append(ventana)
    return True


def ventanas():
    """Los marcos de las ventanas que se ven, de adelante hacia atrás."""
    _vistas.clear()
    u.EnumWindows(_anotar, 0)
    marcos = (_marco(v) for v in _vistas if _sirve(v))
    return [m for m in marcos if m and m[2] > m[0] and m[3] - m[1] > 30]


def mirar(escala):
    return armar(areas_de_trabajo(), ventanas(), escala)


def pantalla_completa():
    """Un juego, un video o una presentación ocupando todo el monitor."""
    ventana = u.GetForegroundWindow()
    if not ventana or _es_escritorio(ventana):
        return False
    # Una ventana maximizada con la barra de tareas oculta también cubre todo, pero conserva el título
    if u.GetWindowLongW(ventana, -16) & CON_TITULO == CON_TITULO:
        return False
    info, marco = _info(u.MonitorFromWindow(ventana, 2)), _marco(ventana)
    if not info or not marco:
        return False
    i, t, d, b = _caja(info.todo)
    return marco[0] <= i and marco[1] <= t and marco[2] >= d and marco[3] >= b


def aumento(x, y):
    """Cuánto agranda las cosas Windows en el monitor donde está ese punto: 1,5 es 150 %."""
    horizontal, vertical = c_uint(96), c_uint(96)
    _shcore.GetDpiForMonitor(u.MonitorFromPoint(POINT(int(x), int(y)), 2), 0, byref(horizontal), byref(vertical))
    return horizontal.value / 96
