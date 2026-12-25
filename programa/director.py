"""Decide qué escena toca y dónde se hace. No sabe nada de Windows ni de dibujar."""

import random
from typing import NamedTuple

from .cuerpo import entre

UNIDAD = 360 / 476 / 1.5  # cuántos píxeles mide una unidad del dibujo cuando Windows no agranda nada
SIN_NADIE = 300  # segundos sin tocar la compu
PARTIDA = 300  # segundos a pantalla completa para que Raika salga diciendo que fue el lag


class Escena(NamedTuple):
    titulo: str
    lugares: dict  # quién actúa → a qué distancia del primero, en unidades del dibujo
    vueltas: int = 1
    repite: int = 0  # cada cuántos segundos vuelve mientras la compu siga así


ESCENAS = {
    "que-calor": Escena("¡Qué calor!", {"komugi": 0, "fuyu": 350}, 3, 90),
    "sin-memoria": Escena("Sin memoria", {"komugi": 0}, 2, 120),
    "poca-bateria": Escena("Poca batería", {"raika": 0, "nemu": 350}, 2, 180),
    "sin-nadie": Escena("No hay nadie", {"komugi": 0, "nemu": 205, "mikan": 408, "fuyu": 612, "raika": 815}, 2),
    "lag": Escena("¡Fue el lag!", {"raika": 0}),
    "merienda": Escena("Merienda", {"komugi": 0}),
    "cabezazo": Escena("Cabezazo", {"nemu": 0}),
    "un-mate": Escena("¿Un mate?", {"nemu": 0, "komugi": 290}),
    "una-partida": Escena("¿Una partida?", {"raika": 0, "nemu": 350}),
    "parpadeo": Escena("El que parpadea pierde", {"raika": 0, "mikan": 350}),
    "torre": Escena("Torre de mandarinas", {"komugi": 0, "mikan": 400}),
    "abrazo": Escena("Abrazo", {"fuyu": 0, "mikan": 290}, 2),
    "la-ola": Escena("La ola", {"komugi": 0, "raika": 268, "fuyu": 545, "nemu": 790, "mikan": 1045}, 2),
}
TRANQUILAS = [n for n, e in ESCENAS.items() if n not in ("sin-nadie", "lag") and not e.repite]


class Umbral:
    """Se prende con varias lecturas seguidas y se apaga con margen, para no estar yendo y viniendo."""

    def __init__(self, prende, apaga, seguidas=3):
        self.prende, self.apaga, self.seguidas = prende, apaga, seguidas
        self.cuenta, self.activo = 0, False

    def leer(self, valor):
        if valor is None or valor < self.apaga:
            self.cuenta, self.activo = 0, False
        elif valor >= self.prende:
            self.cuenta += 1
            self.activo = self.activo or self.cuenta >= self.seguidas
        else:
            self.cuenta = 0


class Director:
    def __init__(self, ahora, semilla=None):
        self.azar = random.Random(semilla)
        self.umbrales = {"que-calor": Umbral(80, 74), "sin-memoria": Umbral(90, 85), "poca-bateria": Umbral(-20, -24)}
        self.desde = dict.fromkeys(ESCENAS, 0)  # a partir de cuándo se puede repetir cada una
        self.tranquila = ahora + 40
        self.bolsa, self.ultima, self.pendiente, self.solos = [], None, None, False

    def sentir(self, lectura):
        self.umbrales["que-calor"].leer(lectura.calor)
        self.umbrales["sin-memoria"].leer(lectura.memoria)
        self.umbrales["poca-bateria"].leer(None if lectura.bateria is None else -lectura.bateria)

    def activas(self):
        return [n for n, u in self.umbrales.items() if u.activo]

    def sospechas(self):
        """Lo que ya pasó el límite, aunque todavía no se sepa si es un pico corto."""
        return [n for n, u in self.umbrales.items() if u.activo or u.cuenta]

    def volver(self, duracion):
        """Se cerró lo que estaba a pantalla completa: cuentan cómo estuvo."""
        if self.umbrales["que-calor"].activo:
            self.desde["que-calor"] = 0
        elif duracion >= PARTIDA:
            self.pendiente = "lag"

    def elegir(self, ahora, presentes):
        def puede(nombre):
            return ESCENAS[nombre].lugares.keys() <= set(presentes) and ahora >= self.desde[nombre]
        if self.solos:
            return "sin-nadie" if puede("sin-nadie") else None
        pendiente, self.pendiente = self.pendiente, None
        if pendiente and puede(pendiente):
            return pendiente
        activas = [n for n in self.activas() if ESCENAS[n].lugares.keys() <= set(presentes)]
        if activas:
            return next((n for n in activas if puede(n)), None)
        if ahora < self.tranquila:
            return None
        self.tranquila = ahora + 20
        if not any(map(puede, self.bolsa)):  # se mezclan todas y no se repite ninguna hasta que pasaron las demás
            self.bolsa = self.azar.sample(TRANQUILAS, len(TRANQUILAS))
            self.bolsa.sort(key=lambda n: n == self.ultima)  # tampoco dos veces seguidas la misma
        nombre = next((n for n in self.bolsa if puede(n)), None)
        if nombre:
            self.bolsa.remove(nombre)
            self.ultima = nombre
        return nombre

    def termino(self, nombre, ahora, completa=True):
        self.desde[nombre] = ahora + (ESCENAS[nombre].repite if completa else 20)
        self.tranquila = ahora + self.azar.uniform(90, 210)


def buscar_lugar(nombre, mundo, escala, donde):
    """El piso donde entra la escena y queda más cerca de todos: (x del primero, piso), o `None`.

    `donde` dice en qué punto está cada uno.
    """
    lugares = {q: x * UNIDAD * escala for q, x in ESCENAS[nombre].lugares.items()}
    opciones = []
    for piso in mundo.pisos:
        a = max(piso.a + 30 * escala, mundo.izquierda + 72 * escala)
        b = min(piso.b - 30 * escala, mundo.derecha - 72 * escala) - max(lugares.values())
        if a > b or piso.y - mundo.techo < 175 * escala:  # arriba tienen que entrar los globos
            continue
        x = entre(sum(donde[q][0] - d for q, d in lugares.items()) / len(lugares), a, b)
        lejos = sum(abs(donde[q][0] - x - d) + 1.5 * abs(donde[q][1] - piso.y) for q, d in lugares.items())
        opciones.append((lejos, x, piso))
    return min(opciones)[1:] if opciones else None


def sigue_en_pie(nombre, x, piso, mundo, escala):
    """Si el piso sigue ahí para todos los que actúan."""
    fin = x + max(ESCENAS[nombre].lugares.values()) * UNIDAD * escala
    return any(abs(p.y - piso.y) < 3 and p.a < x and fin < p.b for p in mundo.pisos)
