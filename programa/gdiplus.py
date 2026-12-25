"""Lo mínimo de GDI+, que ya viene con Windows: abrir imágenes, espejarlas, girarlas y agrandarlas, y dibujar un globo con texto."""

import ctypes
from ctypes import POINTER, Structure, byref, c_float, c_int, c_uint, c_void_p, c_wchar_p

PARGB = 0xE200B  # 4 bytes por punto, con la transparencia ya multiplicada
_g = ctypes.WinDLL("gdiplus")


class _Inicio(Structure):
    _fields_ = [("version", c_uint), ("aviso", c_void_p), ("sin_hilo", c_int), ("sin_codecs", c_int)]


class _Caja(Structure):
    _fields_ = [("x", c_float), ("y", c_float), ("ancho", c_float), ("alto", c_float)]


class _Datos(Structure):
    _fields_ = [("ancho", c_uint), ("alto", c_uint), ("fila", c_int), ("formato", c_int), ("memoria", c_void_p), ("reservado", c_void_p)]


def _funcion(nombre, *tipos):
    f = getattr(_g, nombre)
    f.argtypes, f.restype = tipos, c_int

    def llamar(*datos):
        error = f(*datos)
        if error:
            raise OSError(f"{nombre} devolvió {error}")
    return llamar


_salida = POINTER(c_void_p)
_iniciar = _funcion("GdiplusStartup", _salida, POINTER(_Inicio), c_void_p)
_abrir = _funcion("GdipCreateBitmapFromFile", c_wchar_p, _salida)
_desde_memoria = _funcion("GdipCreateBitmapFromScan0", c_int, c_int, c_int, c_int, c_void_p, _salida)
_trabar = _funcion("GdipBitmapLockBits", c_void_p, c_void_p, c_uint, c_int, POINTER(_Datos))
_destrabar = _funcion("GdipBitmapUnlockBits", c_void_p, POINTER(_Datos))
_soltar = _funcion("GdipDisposeImage", c_void_p)
_pincel = _funcion("GdipGetImageGraphicsContext", c_void_p, _salida)
_soltar_pincel = _funcion("GdipDeleteGraphics", c_void_p)
_suavizado = _funcion("GdipSetInterpolationMode", c_void_p, c_int)
_centrado = _funcion("GdipSetPixelOffsetMode", c_void_p, c_int)
_matriz = _funcion("GdipCreateMatrix2", *[c_float] * 6, _salida)
_usar_matriz = _funcion("GdipSetWorldTransform", c_void_p, c_void_p)
_soltar_matriz = _funcion("GdipDeleteMatrix", c_void_p)
_estampar = _funcion("GdipDrawImageRectI", c_void_p, c_void_p, c_int, c_int, c_int, c_int)
_icono = _funcion("GdipCreateHICONFromBitmap", c_void_p, _salida)

_limar = _funcion("GdipSetSmoothingMode", c_void_p, c_int)
_limar_letras = _funcion("GdipSetTextRenderingHint", c_void_p, c_int)
_camino = _funcion("GdipCreatePath", c_int, _salida)
_curva = _funcion("GdipAddPathCurve", c_void_p, c_void_p, c_int)
_recta = _funcion("GdipAddPathLine", c_void_p, *[c_float] * 4)
_cerrar_camino = _funcion("GdipClosePathFigure", c_void_p)
_soltar_camino = _funcion("GdipDeletePath", c_void_p)
_color = _funcion("GdipCreateSolidFill", c_uint, _salida)
_soltar_color = _funcion("GdipDeleteBrush", c_void_p)
_lapiz = _funcion("GdipCreatePen1", c_uint, c_float, c_int, _salida)
_puntas = _funcion("GdipSetPenLineJoin", c_void_p, c_int)
_soltar_lapiz = _funcion("GdipDeletePen", c_void_p)
_rellenar = _funcion("GdipFillPath", c_void_p, c_void_p, c_void_p)
_trazar = _funcion("GdipDrawPath", c_void_p, c_void_p, c_void_p)
_familia = _funcion("GdipCreateFontFamilyFromName", c_wchar_p, c_void_p, _salida)
_familia_comun = _funcion("GdipGetGenericFontFamilySansSerif", _salida)
_soltar_familia = _funcion("GdipDeleteFontFamily", c_void_p)
_letra = _funcion("GdipCreateFont", c_void_p, c_float, c_int, c_int, _salida)
_soltar_letra = _funcion("GdipDeleteFont", c_void_p)
_formato = _funcion("GdipCreateStringFormat", c_int, c_int, _salida)
_alinear = _funcion("GdipSetStringFormatAlign", c_void_p, c_int)
_escribir = _funcion("GdipDrawString", c_void_p, c_wchar_p, c_int, c_void_p, POINTER(_Caja), c_void_p, c_void_p)
_medir = _funcion("GdipMeasureString", c_void_p, c_wchar_p, c_int, c_void_p, POINTER(_Caja), c_void_p, POINTER(_Caja), c_void_p, c_void_p)

_llave = c_void_p()
_iniciar(byref(_llave), byref(_Inicio(1, None, 0, 0)), None)


def leer(archivo):
    """Una imagen como (ancho, alto, bytes)."""
    imagen, d = c_void_p(), _Datos()
    _abrir(archivo, byref(imagen))
    _trabar(imagen, None, 1, PARGB, byref(d))
    try:
        return d.ancho, d.alto, b"".join(ctypes.string_at(d.memoria + y * d.fila, d.ancho * 4) for y in range(d.alto))
    finally:
        _destrabar(imagen, byref(d))
        _soltar(imagen)


class Lienzo:
    """Dibuja sobre una memoria ajena, por ejemplo la de una ventana."""

    def __init__(self, memoria, ancho, alto):
        self.imagen, self.pincel = c_void_p(), c_void_p()
        _desde_memoria(ancho, alto, ancho * 4, PARGB, memoria, byref(self.imagen))
        _pincel(self.imagen, byref(self.pincel))
        _centrado(self.pincel, 4)

    def estampar(self, puntos, ancho, alto, matriz, exacto):
        """`exacto`: copia punto por punto, sin mezclar vecinos."""
        origen, m = c_void_p(), c_void_p()
        _desde_memoria(ancho, alto, ancho * 4, PARGB, puntos, byref(origen))
        _matriz(*matriz, byref(m))
        _usar_matriz(self.pincel, m)
        _suavizado(self.pincel, 5 if exacto else 6)
        _estampar(self.pincel, origen, 0, 0, ancho, alto)
        _soltar_matriz(m)
        _soltar(origen)

    def mover(self, *matriz):
        """Lo que se dibuje después sale corrido, agrandado o dado vuelta según esta matriz."""
        m = c_void_p()
        _matriz(*matriz, byref(m))
        _usar_matriz(self.pincel, m)
        _soltar_matriz(m)

    def silueta(self, contorno, punta, relleno, linea, grueso):
        """Una mancha de bordes curvos que termina en una punta."""
        camino, color, lapiz = c_void_p(), c_void_p(), c_void_p()
        _camino(0, byref(camino))
        _curva(camino, (c_float * (2 * len(contorno)))(*[n for p in contorno for n in p]), len(contorno))
        _recta(camino, *contorno[-1], *punta)
        _cerrar_camino(camino)
        _color(relleno, byref(color))
        _lapiz(linea, grueso, 2, byref(lapiz))
        _puntas(lapiz, 2)
        _limar(self.pincel, 4)
        _rellenar(self.pincel, color, camino)
        _trazar(self.pincel, lapiz, camino)
        _soltar_lapiz(lapiz)
        _soltar_color(color)
        _soltar_camino(camino)

    def medir(self, texto, letra, ancho):
        caja = _Caja()
        _medir(self.pincel, texto, -1, letra.id, byref(_Caja(0, 0, ancho, 9999)), letra.formato, byref(caja), None, None)
        return caja.ancho, caja.alto

    def escribir(self, texto, letra, x, y, ancho, alto, color):
        """Centrado en esa caja."""
        tinta = c_void_p()
        _color(color, byref(tinta))
        _limar_letras(self.pincel, 4)
        _escribir(self.pincel, texto, -1, letra.id, byref(_Caja(x, y, ancho, alto)), letra.formato, tinta)
        _soltar_color(tinta)

    def icono(self):
        i = c_void_p()
        _icono(self.imagen, byref(i))
        return i.value

    def cerrar(self):
        _soltar_pincel(self.pincel)
        _soltar(self.imagen)


class Letra:
    def __init__(self, nombre, alto, negrita):
        familia, self.id, self.formato = c_void_p(), c_void_p(), c_void_p()
        try:
            _familia(nombre, None, byref(familia))
        except OSError:  # no está instalada
            _familia_comun(byref(familia))
        _letra(familia, alto, 1 if negrita else 0, 2, byref(self.id))
        _soltar_familia(familia)
        _formato(0, 0, byref(self.formato))
        _alinear(self.formato, 1)

    def cerrar(self):
        _soltar_letra(self.id)
