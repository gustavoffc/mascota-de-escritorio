"""Los cuadros de cada personaje, comprimidos en memoria, y cómo se ponen en su lugar."""

import json
import os
import zlib
from math import ceil, cos, floor, radians, sin

from .cuerpo import ALTO

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dibujos")
TRAMO = {"aire": "vuela"}  # los demás modos se llaman igual que su tramo


class Album:
    """Los movimientos de un personaje o, con `de_a_poco`, una escena que se lee del disco cuadro por cuadro."""

    def __init__(self, nombre, de_a_poco=False):
        self.archivo = open(os.path.join(CARPETA, f"{nombre}.dat"), "rb")
        datos = json.loads(self.archivo.readline())
        # `pies` es el lugar de la hoja donde apoya el personaje, o el primero de la escena
        self.cps, self.pies, self.orden, self.recortes = (datos[k] for k in ("cps", "pies", "orden", "recortes"))
        self.tramos = datos.get("tramos")
        self.inicio, self.bulto = self.archivo.tell(), None
        self.zoom = 1 / 1.5  # cuánto se achica el dibujo cuando Windows no agranda nada
        if not de_a_poco:
            self.bulto = self.archivo.read()
            self.archivo.close()

    def cerrar(self):
        self.archivo.close()

    def _bytes(self, desde, largo):
        if self.bulto is not None:
            return self.bulto[desde:desde + largo]
        self.archivo.seek(self.inicio + desde)
        return self.archivo.read(largo)

    def cual(self, modo, t):
        """El número de dibujo para ese momento. Los cuadros iguales tienen el mismo número."""
        desde, hasta = self.tramos[TRAMO.get(modo, modo)]
        n = int(t * self.cps * (.5 if modo == "quieta" else 1))
        return self.orden[min(desde + n, hasta - 1) if modo == "cae" else desde + n % (hasta - desde)]

    def abrir(self, cual):
        x, y, ancho, alto, desde, largo = self.recortes[cual]
        return x, y, ancho, alto, zlib.decompress(self._bytes(desde, largo))

    def ubicar(self, cual, escala, mira=1, giro=0.0, aplaste=0.0):
        """Dónde cae el dibujo respecto de los pies: (izquierda, arriba, ancho, alto) y la matriz para dibujarlo ahí."""
        x, y, ancho, alto = self.recortes[cual][:4]
        k = self.zoom * escala
        k = 1 if abs(k - 1) < .01 else k
        c, s = cos(radians(giro)), sin(radians(giro))
        ex, ey, medio = 1 + aplaste * .5, 1 - aplaste, ALTO * escala / 2
        # Se espeja, gira alrededor de la panza y se aplasta contra el piso
        a, b, cc, d = ex * c * mira * k, ey * s * mira * k, -ex * s * k, ey * c * k
        x, y = x - self.pies[0], y - self.pies[1]
        tx = a * x + cc * y - ex * s * medio
        ty = b * x + d * y - ey * (1 - c) * medio
        xs = [tx + a * u + cc * v for u in (0, ancho) for v in (0, alto)]
        ys = [ty + b * u + d * v for u in (0, ancho) for v in (0, alto)]
        izquierda, arriba = floor(min(xs) + 1e-6), floor(min(ys) + 1e-6)
        caja = izquierda, arriba, ceil(max(xs) - 1e-6) - izquierda, ceil(max(ys) - 1e-6) - arriba
        return caja, (a, b, cc, d, tx - izquierda, ty - arriba), k == 1 and not giro and not aplaste
