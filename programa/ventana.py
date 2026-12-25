"""La ventana transparente de cada mascota, el ícono de la barra y el menú."""

import ctypes
import uuid
from ctypes import POINTER, Structure, byref, c_int, c_ssize_t, c_ubyte, c_uint, c_void_p, c_wchar, c_wchar_p, sizeof
from ctypes.wintypes import DWORD, HWND, LPARAM, LPCWSTR, MSG, POINT, SIZE, WORD, WPARAM

from .escritorio import u
from .gdiplus import Lienzo

g, k, s = ctypes.WinDLL("gdi32"), ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("shell32")
RESPUESTA = ctypes.WINFUNCTYPE(c_ssize_t, HWND, c_uint, WPARAM, LPARAM)


class Clase(Structure):
    _fields_ = [("estilo", c_uint), ("atender", RESPUESTA), ("extra", c_int), ("extra2", c_int), ("programa", c_void_p), ("icono", c_void_p),
                ("cursor", c_void_p), ("fondo", c_void_p), ("menu", LPCWSTR), ("nombre", LPCWSTR)]


class Mezcla(Structure):
    _fields_ = [("como", c_ubyte), ("marcas", c_ubyte), ("fuerza", c_ubyte), ("transparencia", c_ubyte)]


class Mapa(Structure):
    _fields_ = [("medida", DWORD), ("ancho", c_int), ("alto", c_int), ("planos", WORD), ("bits", WORD), ("resto", DWORD * 7)]


class Aviso(Structure):
    _fields_ = [("medida", DWORD), ("ventana", HWND), ("numero", c_uint), ("marcas", c_uint), ("mensaje", c_uint), ("icono", c_void_p),
                ("texto", c_wchar * 128), ("estado", DWORD), ("mascara", DWORD), ("info", c_wchar * 256), ("version", c_uint),
                ("titulo", c_wchar * 64), ("info_marcas", DWORD), ("guia", c_ubyte * 16), ("globo", c_void_p)]


def _firma(f, vuelve, *tipos):
    f.argtypes, f.restype = tipos, vuelve


_firma(k.GetModuleHandleW, c_void_p, c_wchar_p)
_firma(k.CreateMutexW, c_void_p, c_void_p, c_int, c_wchar_p)
_firma(u.DefWindowProcW, c_ssize_t, HWND, c_uint, WPARAM, LPARAM)
_firma(u.CreateWindowExW, HWND, DWORD, c_wchar_p, c_wchar_p, DWORD, c_int, c_int, c_int, c_int, HWND, c_void_p, c_void_p, c_void_p)
_firma(u.LoadCursorW, c_void_p, c_void_p, c_void_p)
_firma(u.UpdateLayeredWindow, c_int, HWND, c_void_p, POINTER(POINT), POINTER(SIZE), c_void_p, POINTER(POINT), DWORD, POINTER(Mezcla), DWORD)
_firma(u.SetWindowPos, c_int, HWND, HWND, c_int, c_int, c_int, c_int, c_uint)
_firma(u.TrackPopupMenu, c_int, c_void_p, c_uint, c_int, c_int, c_int, HWND, c_void_p)
_firma(u.AppendMenuW, c_int, c_void_p, c_uint, c_void_p, c_wchar_p)
_firma(u.CreatePopupMenu, c_void_p)
_firma(u.SetProcessDpiAwarenessContext, c_int, c_void_p)
_firma(u.MessageBoxW, c_int, HWND, c_wchar_p, c_wchar_p, c_uint)
_firma(u.ShowWindow, c_int, HWND, c_int)
_firma(u.SetCapture, HWND, HWND)
_firma(u.RegisterPowerSettingNotification, c_void_p, HWND, c_void_p, DWORD)
_firma(u.UnregisterPowerSettingNotification, c_int, c_void_p)
for f in (u.DestroyMenu, u.DestroyWindow, u.SetForegroundWindow, u.DestroyIcon, g.DeleteDC, g.DeleteObject):
    _firma(f, c_int, c_void_p)
_firma(g.CreateCompatibleDC, c_void_p, c_void_p)
_firma(g.CreateDIBSection, c_void_p, c_void_p, POINTER(Mapa), c_uint, POINTER(c_void_p), c_void_p, DWORD)
_firma(g.SelectObject, c_void_p, c_void_p, c_void_p)
_firma(s.Shell_NotifyIconW, c_int, DWORD, POINTER(Aviso))

AVISO_ICONO = 0x8001
BARRA_CREADA = u.RegisterWindowMessageW("TaskbarCreated")
APRETAR, LEVANTAR, DERECHO, PERDIO_EL_MOUSE = 0x201, 0x202, 0x205, 0x215
CERRAR, APAGAR, AL_ACTIVAR, ENERGIA = 0x10, 0x16, 0x21, 0x218
ESTADO_DE_LA_PANTALLA = uuid.UUID("6fe69556-704a-47a0-8f24-c28d936fda47").bytes_le

eventos = []


@RESPUESTA
def _atender(ventana, mensaje, w, l):
    """Los mensajes solo se anotan; se atienden después, fuera de Windows, para no pisarse."""
    if mensaje == APRETAR:
        u.SetCapture(ventana)
        eventos.append(("agarrar", ventana))
    elif mensaje == LEVANTAR:
        u.ReleaseCapture()  # avisa con PERDIO_EL_MOUSE, que también cubre las interrupciones
    elif mensaje == PERDIO_EL_MOUSE:
        eventos.append(("soltar", ventana))
    elif mensaje == DERECHO or mensaje == AVISO_ICONO and l in (LEVANTAR, DERECHO):
        eventos.append(("menu", ventana))
    elif mensaje == CERRAR or mensaje == APAGAR and w:
        eventos.append(("cerrar", ventana))
    elif mensaje == ENERGIA:
        if w == 0x8013 and ctypes.string_at(l, 16) == ESTADO_DE_LA_PANTALLA:
            eventos.append(("pantalla encendida" if ctypes.string_at(l + 20, 1) != b"\0" else "pantalla apagada", ventana))
        return 1
    elif mensaje == BARRA_CREADA:
        eventos.append(("barra nueva", ventana))
    elif mensaje == AL_ACTIVAR:
        return 3  # recibe el clic sin sacarle el teclado a lo que estabas usando
    else:
        return u.DefWindowProcW(ventana, mensaje, w, l)
    return 0


def preparar():
    """Devuelve `False` si ya hay otra abierta: abrirla dos veces no trae el doble de mascotas."""
    u.SetProcessDpiAwarenessContext(-4)
    k.CreateMutexW(None, 1, "Mascota-ya-abierta")
    if ctypes.get_last_error() == 183:
        return False
    clase = Clase(atender=_atender, programa=k.GetModuleHandleW(None), cursor=u.LoadCursorW(None, 32649), nombre="Mascota")
    return bool(u.RegisterClassW(byref(clase)))


def esperar(segundos):
    """Espera hasta que pase algo o se cumpla el tiempo, y devuelve lo que pasó."""
    u.MsgWaitForMultipleObjectsEx(0, None, max(0, int(segundos * 1000)), 0x04FF, 4)
    mensaje = MSG()
    while u.PeekMessageW(byref(mensaje), None, 0, 0, 1):
        u.TranslateMessage(byref(mensaje))
        u.DispatchMessageW(byref(mensaje))
    pasaron = eventos[:]
    eventos.clear()
    return pasaron


def puntero():
    p = POINT()
    u.GetCursorPos(byref(p))
    return p.x, p.y


def _crear(estilo):
    return u.CreateWindowExW(estilo, "Mascota", "Mascota", 0x80000000, 0, 0, 1, 1, None, None, k.GetModuleHandleW(None), None)


class Ventana:
    """Una ventana con la forma exacta del dibujo: los clics en lo transparente pasan de largo."""

    def __init__(self):
        self.id = _crear(0x80000 | 0x8 | 0x80 | 0x08000000)  # por capas, siempre visible, sin botón en la barra, sin tomar el teclado
        self.dc = g.CreateCompatibleDC(None)
        self.mapa = self.lienzo = None
        self.ancho = self.alto = 0
        self.visible = False

    def _agrandar(self, ancho, alto):
        """El lienzo solo crece; así casi nunca hay que hacer otro."""
        if ancho <= self.ancho and alto <= self.alto:
            return
        self._tirar()
        self.ancho, self.alto = max(ancho, self.ancho), max(alto, self.alto)
        memoria = c_void_p()
        self.mapa = g.CreateDIBSection(None, byref(Mapa(40, self.ancho, -self.alto, 1, 32)), 0, byref(memoria), None, 0)
        if not self.mapa:
            raise MemoryError("Windows no dio lugar para dibujar")
        self.memoria = memoria.value
        g.SelectObject(self.dc, self.mapa)
        self.lienzo = Lienzo(self.memoria, self.ancho, self.alto)

    def _tirar(self):
        if self.lienzo:
            self.lienzo.cerrar()
            g.DeleteObject(self.mapa)

    def mostrar(self, x, y, ancho, alto, puntos, medida, matriz, exacto):
        self.pintar(x, y, ancho, alto, lambda lienzo: lienzo.estampar(puntos, *medida, matriz, exacto))

    def pintar(self, x, y, ancho, alto, dibujar):
        """Borra, llama a `dibujar` con el lienzo y muestra el resultado en ese lugar de la pantalla."""
        self._agrandar(ancho, alto)
        ctypes.memset(self.memoria, 0, self.ancho * 4 * alto)
        dibujar(self.lienzo)
        u.UpdateLayeredWindow(self.id, None, byref(POINT(x, y)), byref(SIZE(ancho, alto)), self.dc, byref(POINT(0, 0)), 0,
                              byref(Mezcla(0, 0, 255, 1)), 2)
        self.ver(True)

    def mover(self, x, y):
        u.SetWindowPos(self.id, None, x, y, 0, 0, 0x1 | 0x4 | 0x10)

    def al_frente(self):
        u.SetWindowPos(self.id, -1, 0, 0, 0, 0, 0x1 | 0x2 | 0x10)

    def vaciar(self):
        """No se ve nada, pero la ventana sigue ahí y no pierde el mouse que la está apretando."""
        self.mostrar(0, 0, 1, 1, bytes(4), (1, 1), (1, 0, 0, 1, 0, 0), True)

    def ver(self, visible):
        if self.visible != visible:
            self.visible = visible
            u.ShowWindow(self.id, 4 if visible else 0)
            if visible:
                self.al_frente()

    def cerrar(self):
        u.DestroyWindow(self.id)
        g.DeleteDC(self.dc)
        self._tirar()


class Icono:
    """El ícono al lado del reloj. Su ventana nunca se ve, pero es la que recibe los clics."""

    def __init__(self, album):
        lado = 32
        x, y, ancho, alto, puntos = album.abrir(album.cual("quieta", 0))
        memoria = ctypes.create_string_buffer(lado * lado * 4)
        lienzo, zoom = Lienzo(memoria, lado, lado), lado / max(ancho, alto)
        lienzo.estampar(puntos, ancho, alto, (zoom, 0, 0, zoom, (lado - ancho * zoom) / 2, (lado - alto * zoom) / 2), False)
        self.dibujo = lienzo.icono()
        lienzo.cerrar()
        self.ventana = _crear(0x80)
        self.aviso = Aviso(sizeof(Aviso), self.ventana, 1, 7, AVISO_ICONO, self.dibujo, "Mascota")
        self.poner()
        self.energia = u.RegisterPowerSettingNotification(self.ventana, ESTADO_DE_LA_PANTALLA, 0)

    def poner(self):
        s.Shell_NotifyIconW(0, byref(self.aviso))

    def cerrar(self):
        u.UnregisterPowerSettingNotification(self.energia)
        s.Shell_NotifyIconW(2, byref(self.aviso))
        u.DestroyIcon(self.dibujo)
        u.DestroyWindow(self.ventana)


def menu(ventana, renglones):
    """Abre el menú donde está el puntero y devuelve el texto elegido.

    Cada renglón es (texto, tildado), (texto, [renglones]) para un submenú, (texto, None) si no se puede elegir, o `None` para una raya.
    """
    textos = []

    def armar(renglones):
        lista = u.CreatePopupMenu()
        for renglon in renglones:
            if not renglon:
                u.AppendMenuW(lista, 0x800, 0, None)
            elif isinstance(renglon[1], list):
                u.AppendMenuW(lista, 0x10, armar(renglon[1]), renglon[0])
            else:
                textos.append(renglon[0])
                u.AppendMenuW(lista, 1 if renglon[1] is None else 8 if renglon[1] else 0, len(textos), renglon[0])
        return lista
    lista = armar(renglones)
    u.SetForegroundWindow(ventana)  # si no, el menú no se cierra al hacer clic afuera
    elegido = u.TrackPopupMenu(lista, 0x100 | 0x80 | 0x2, *puntero(), 0, ventana, None)
    u.DestroyMenu(lista)
    return textos[elegido - 1] if elegido else None


def avisar(texto):
    u.MessageBoxW(None, texto, "Mascota", 0x10)
