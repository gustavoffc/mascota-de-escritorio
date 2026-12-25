"""Qué usa cada programa: memoria, procesador y placa de video.

Sale todo de listas que Windows ya tiene hechas: no se abre ni se toca ningún programa que esté andando, así
que tampoco molesta a los juegos ni a sus antitrampas. Del archivo solo se lee la etiqueta con el nombre.
"""

import ctypes
from ctypes import POINTER, Structure, byref, c_double, c_int, c_longlong, c_uint, c_ulonglong, c_ushort, c_void_p, c_wchar_p, cast, sizeof
from time import perf_counter
from typing import NamedTuple

_nt, _pdh, _ver = ctypes.WinDLL("ntdll"), ctypes.WinDLL("pdh"), ctypes.WinDLL("version")
_nt.NtQuerySystemInformation.argtypes = c_int, c_void_p, c_uint, POINTER(c_uint)
_pdh.PdhOpenQueryW.argtypes = c_wchar_p, c_void_p, POINTER(c_void_p)
_pdh.PdhAddEnglishCounterW.argtypes = c_void_p, c_wchar_p, c_void_p, POINTER(c_void_p)
_pdh.PdhCollectQueryData.argtypes = _pdh.PdhCloseQuery.argtypes = (c_void_p,)
_pdh.PdhGetFormattedCounterArrayW.argtypes = c_void_p, c_uint, POINTER(c_uint), POINTER(c_uint), c_void_p
_ver.GetFileVersionInfoSizeW.argtypes = c_wchar_p, c_void_p
_ver.GetFileVersionInfoW.argtypes = c_wchar_p, c_uint, c_uint, c_void_p
_ver.VerQueryValueW.argtypes = c_void_p, c_wchar_p, POINTER(c_void_p), POINTER(c_uint)


class _Texto(Structure):
    _fields_ = [("largo", c_ushort), ("lugar", c_ushort), ("letras", c_void_p)]


class _Proceso(Structure):
    _fields_ = [("siguiente", c_uint), ("hilos", c_uint), ("memoria", c_longlong), ("resto", c_uint * 2), ("ciclos", c_ulonglong), ("creado", c_longlong),
                ("suyo", c_longlong), ("de_windows", c_longlong), ("nombre", _Texto), ("prioridad", c_int), ("pid", c_void_p), ("padre", c_void_p)]


class _Ruta(Structure):
    _fields_ = [("pid", c_void_p), ("ruta", _Texto)]


class _Valor(Structure):
    _fields_ = [("nombre", c_wchar_p), ("estado", c_uint), ("valor", c_double)]


class Proceso(NamedTuple):
    exe: str
    padre: int
    creado: int
    memoria: int  # bytes, lo mismo que muestra el Administrador de tareas
    trabajo: int  # tiempo de procesador que lleva usado, en décimas de microsegundo


class Foto(NamedTuple):
    cuando: float
    procesos: dict  # pid → Proceso


def sacar_foto():
    medida = c_uint(1 << 20)
    while True:
        lugar = ctypes.create_string_buffer(medida.value)
        error = _nt.NtQuerySystemInformation(5, lugar, medida, byref(medida)) & 0xFFFFFFFF
        if not error:
            break
        if error != 0xC0000004:  # que falte lugar es normal: se abrieron programas recién
            raise OSError(f"Windows no dio la lista de programas: {error:x}")
        medida.value += 1 << 16
    procesos, aca = {}, 0
    while True:
        p = _Proceso.from_buffer(lugar, aca)
        nombre = ctypes.wstring_at(p.nombre.letras, p.nombre.largo // 2) if p.nombre.letras else ""
        procesos[p.pid or 0] = Proceso(nombre, p.padre or 0, p.creado, p.memoria, p.suyo + p.de_windows)
        if not p.siguiente:
            return Foto(perf_counter(), procesos)
        aca += p.siguiente


class Placa:
    """Cuánto usa cada programa una placa de video. Recién contesta a la segunda vez que se le pregunta."""

    def __init__(self):
        self.consulta, self.contador = c_void_p(), c_void_p()
        if _pdh.PdhOpenQueryW(None, None, byref(self.consulta)) or _pdh.PdhAddEnglishCounterW(
                self.consulta, r"\GPU Engine(*)\Utilization Percentage", None, byref(self.contador)):
            raise OSError("Windows no informa el uso de la placa")

    def leer(self, luid):
        """Un diccionario pid → porcentaje, tomando de cada programa la parte de la placa que más usa."""
        medida, cuantos, uso = c_uint(0), c_uint(0), {}
        if _pdh.PdhCollectQueryData(self.consulta):
            return uso
        _pdh.PdhGetFormattedCounterArrayW(self.contador, 0x200, byref(medida), byref(cuantos), None)
        lugar = ctypes.create_string_buffer(max(1, medida.value))
        if not medida.value or _pdh.PdhGetFormattedCounterArrayW(self.contador, 0x200, byref(medida), byref(cuantos), lugar):
            return uso
        cual = f"luid_0x{luid[1]:08x}_0x{luid[0]:08x}_"
        for v in cast(lugar, POINTER(_Valor))[:cuantos.value]:
            nombre = v.nombre.lower()
            if v.estado in (0, 1) and v.valor > 0 and cual in nombre:
                pid = int(nombre.split("_")[1])
                uso[pid] = max(uso.get(pid, 0), min(v.valor, 100))
        return uso

    def cerrar(self):
        _pdh.PdhCloseQuery(self.consulta)


def ruta(pid):
    lugar = ctypes.create_unicode_buffer(1024)
    pedido = _Ruta(pid, _Texto(0, 2046, cast(lugar, c_void_p)))
    return "" if _nt.NtQuerySystemInformation(88, byref(pedido), sizeof(pedido), None) else lugar.value


def descripcion(archivo):
    """El nombre que el programa dice tener («Google Chrome»), o vacío."""
    archivo = r"\\?\GLOBALROOT" + archivo
    medida = _ver.GetFileVersionInfoSizeW(archivo, None)
    datos = ctypes.create_string_buffer(max(1, medida))
    if not medida or not _ver.GetFileVersionInfoW(archivo, 0, medida, datos):
        return ""
    donde, largo = c_void_p(), c_uint()

    def buscar(que):
        return _ver.VerQueryValueW(datos, que, byref(donde), byref(largo)) and largo.value
    if not buscar(r"\VarFileInfo\Translation"):
        return ""
    idioma, letras = cast(donde, POINTER(c_ushort))[:2]
    for campo in ("FileDescription", "ProductName"):
        if buscar(rf"\StringFileInfo\{idioma:04x}{letras:04x}\{campo}"):
            texto = ctypes.wstring_at(donde.value)
            for marca in ("®", "™", "(R)", "(TM)", "(r)", "(tm)"):
                texto = texto.replace(marca, "")
            texto = " ".join(texto.split()).rstrip(".")
            if texto and texto != "Microsoft Windows Operating System":
                return texto
    return ""
