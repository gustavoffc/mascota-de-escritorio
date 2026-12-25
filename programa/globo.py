"""El globo donde hablan. Lo que dicen cambia cada vez, así que se dibuja en el momento."""

import ctypes
import random
from math import ceil, cos, pi, sin, tau

from .gdiplus import Letra, Lienzo
from .ventana import Ventana

LINEA, BLANCO, SUAVE = 0xFF6A3B3C, 0xFFFFFFFF, 0xFF8A6263
ANCHO_MAXIMO, MARGEN, COLA = 290, 16, 20  # en píxeles, cuando Windows no agranda nada
DURA = 8


def contorno(ancho, alto, cola, semilla):
    """El borde como si lo hubieran hecho a mano, desde un lado de la cola hasta el otro."""
    azar = random.Random(semilla)
    ondas = [(azar.uniform(38, 95), azar.uniform(0, tau), azar.uniform(.3, .8)) for _ in range(3)]
    r = min(18, alto / 2)
    recto, parado, vuelta = ancho - 2 * r, alto - 2 * r, r * pi / 2

    def punto(s):
        """El borde a `s` píxeles de la esquina de abajo, yendo para la izquierda, y hacia dónde es afuera."""
        for x, y, dx, dy, cx, cy in ((ancho - r, alto, -1, 0, r, alto - r), (0, alto - r, 0, -1, r, r), (r, 0, 1, 0, ancho - r, r), (ancho, r, 0, 1, ancho - r, alto - r)):
            lado = recto if dx else parado
            if s <= lado:
                return x + dx * s, y + dy * s, dy, -dx
            s -= lado
            if s <= vuelta:
                a = s / r
                nx, ny = dy * cos(a) + dx * sin(a), -dx * cos(a) + dy * sin(a)
                return cx + nx * r, cy + ny * r, nx, ny
            s -= vuelta
        return punto(s)
    total = 2 * (recto + parado) + 4 * vuelta
    arranca, camino = ancho - r - cola + 8, total - 16
    puntos = []
    for n in range(int(camino / 7) + 2):
        s = camino * n / (int(camino / 7) + 1)
        x, y, nx, ny = punto((arranca + s) % total)
        corre = sum(k * sin(s / largo * tau + fase) for largo, fase, k in ondas)
        puntos.append((x + nx * corre, y + ny * corre))
    return puntos


class Globo:
    def __init__(self):
        self.ventana, self.quien, self.dibujado, self.tema = Ventana(), None, None, None
        self.letras, self.zoom = None, 0

    def decir(self, mascota, renglones, zoom, ahora, dura=DURA):
        """`zoom` es cuánto agranda las cosas Windows, no el tamaño de la mascota: el texto siempre se tiene que leer."""
        self.quien, self.renglones, self.desde, self.hasta, self.dibujado = mascota, renglones, ahora, ahora + dura, None
        if zoom != self.zoom:
            self._soltar_letras()
            self.letras, self.zoom = (Letra("Segoe Print", 16 * zoom, True), Letra("Segoe Print", 13 * zoom, False)), zoom
        prueba = ctypes.create_string_buffer(4)
        lienzo, tope = Lienzo(prueba, 1, 1), ANCHO_MAXIMO * zoom
        self.medidas = [lienzo.medir(t, self.letras[n > 0], tope) for n, t in enumerate(renglones)]
        lienzo.cerrar()
        self.ancho = max(90 * zoom, max(m[0] for m in self.medidas)) + MARGEN * zoom
        self.alto = sum(m[1] for m in self.medidas) + MARGEN * .7 * zoom

    @property
    def pausa(self):
        """Cada cuánto hay que redibujarlo: seguido al aparecer, y después apenas tiembla."""
        return .02 if self.dibujado is None or self.dibujado[3] < 1 else 1 / 6

    def callar(self):
        if self.quien:
            self.quien = None
            self.ventana.ver(False)

    def seguir(self, ahora, area):
        """Lo pone arriba de quien habla; si ahí no entra, abajo. `area` es el monitor sin la barra de tareas."""
        if not self.quien:
            return
        if ahora >= self.hasta:
            return self.callar()
        c, z, borde = self.quien.cuerpo, self.zoom, 5 * self.zoom
        izquierda, arriba, derecha, _ = area
        total = self.alto + COLA * z + 2 * borde
        cabeza = c.y - 154 * c.escala  # más arriba que la mandarina de Mikan
        abajo = cabeza - total < arriba
        ancho = ceil(self.ancho + 2 * borde)
        x = max(izquierda, min(derecha - ancho, c.x - self.ancho * .35 - borde))
        y = c.y + 8 * c.escala if abajo else cabeza - total
        cola = max(26 * z, min(self.ancho - 26 * z, c.x - x - borde))
        crece = min(1, .55 + (ahora - self.desde) * 4)
        pose = int((ahora - self.desde) * 6) % 3, round(cola), abajo, crece
        lugar = int(x // 1), int(y // 1)
        if pose != self.dibujado:
            self.dibujado = pose
            self._dibujar(lugar, ancho, ceil(total), borde, cola, abajo, crece, pose[0])
        elif self.ventana.visible:
            self.ventana.mover(*lugar)

    def _dibujar(self, lugar, ancho, alto, borde, cola, abajo, crece, semilla):
        z = self.zoom

        def pintar(lienzo):
            punta = borde + cola, 0 if abajo else alto  # crece desde la punta de la cola
            corrido = (1, 0, 0, 1, borde, borde)
            if abajo:
                corrido = (1, 0, 0, -1, borde, alto - borde)
            a, _, _, d, tx, ty = corrido
            lienzo.mover(z * crece * a, 0, 0, z * crece * d, punta[0] + (tx - punta[0]) * crece, punta[1] + (ty - punta[1]) * crece)
            lado = 7 if self.quien.cuerpo.mira > 0 else -7
            lienzo.silueta(contorno(self.ancho / z, self.alto / z, cola / z, semilla), (cola / z + lado, self.alto / z + COLA), BLANCO, LINEA, 2.4)
            y = borde + (COLA * z if abajo else 0) + MARGEN * .35 * z
            lienzo.mover(crece, 0, 0, crece, punta[0] * (1 - crece), punta[1] * (1 - crece))
            for n, (texto, medida) in enumerate(zip(self.renglones, self.medidas)):
                lienzo.escribir(texto, self.letras[n > 0], borde, y, self.ancho, medida[1] + 2, SUAVE if n else LINEA)
                y += medida[1]
        self.ventana.pintar(*lugar, ancho, alto, pintar)

    def _soltar_letras(self):
        for letra in self.letras or ():
            letra.cerrar()

    def cerrar(self):
        self._soltar_letras()
        self.ventana.cerrar()
