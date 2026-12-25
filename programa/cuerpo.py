"""Cómo se mueve una mascota: caminar, caer, volar y rebotar. No sabe nada de Windows.

Las posiciones van en píxeles: `x` es el centro y `y` son los pies. Son las mismas reglas que `dibujo/zona.js`.
"""

import random
from math import exp, sqrt
from typing import NamedTuple

GRAVEDAD, REBOTE, VELOCIDAD_MAXIMA, SALTO_MAXIMO = 2100, .58, 2400, 520
MEDIO, ALTO = 48, 138  # medio ancho y alto del cuerpo
CORRE, BORDE = 300, 26  # cuando los llaman a actuar; y cuánto le dejan libre a la punta de un piso
# Cada uno a su paso: píxeles por segundo y velocidad de las piernas
PASOS = {"komugi": (62, 1), "nemu": (24, .6), "raika": (88, 1.25), "mikan": (34, .8), "fuyu": (44, 1)}


class Piso(NamedTuple):
    """Un borde donde se puede estar parado."""
    y: float
    a: float
    b: float


class Mundo(NamedTuple):
    pisos: list
    izquierda: float
    derecha: float
    techo: float
    fondo: float  # el piso más bajo: nada puede quedar por debajo


def entre(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


class Cuerpo:
    def __init__(self, quien, x, y, escala=1.0, semilla=None):
        self.paso, self.ritmo = PASOS[quien]
        self.x, self.y, self.escala = x, y, escala
        self.azar = random.Random(semilla).random
        self.vx = self.vy = self.giro = self.vgiro = 0.0
        self.mira = 1 if self.azar() < .5 else -1
        self.aplaste = 0.0  # 0 es normal; al caer se aplasta y vuelve sola
        self.falta = self.golpe = self.t = 0.0
        self.modo = "aire"  # aire, agarrada, quieta, camina o cae
        self.cita = self.brinco = None  # adónde lo llamaron (x, piso), y dónde cae el salto que está dando para llegar

    def pasar(self, modo):
        if self.modo != modo:
            self.t = 0.0
        self.modo = modo

    def ir(self, x, piso):
        self.cita = x, piso

    def liberar(self):
        self.cita = self.brinco = None
        if self.modo != "aire":
            self.falta = .4 + self.azar() * 2

    @property
    def llego(self):
        return bool(self.cita) and self.modo == "quieta" and self.x == self.cita[0] and abs(self.y - self.cita[1].y) < 3

    def agarrar(self):
        self.vx = self.vy = self.vgiro = 0.0
        self.cita = self.brinco = None
        self.pasar("agarrada")

    def esperar(self):
        """Tiene un dedo encima: se queda quieta hasta ver si la levantan o es un clic."""
        if self.modo == "aire":
            self.agarrar()
        else:
            self.pasar("quieta")
            self.falta = 60

    def parar(self):
        """Está hablando: que no se vaya caminando."""
        if self.modo == "camina":
            self.pasar("quieta")
        self.falta = max(self.falta, .6)

    def soltar(self, vx, vy):
        tope = VELOCIDAD_MAXIMA * self.escala
        self.vx, self.vy = entre(vx, -tope, tope), entre(vy, -tope, tope)
        self.vgiro = self.vx / self.escala * .35
        self.golpe, self.brinco = 0.0, None
        self.pasar("aire")

    def saltar(self, altura=None):
        """Salta hasta esa altura en píxeles; sin altura, el saltito de cuando le hacen clic."""
        self.soltar(0, -sqrt(2 * GRAVEDAD * self.escala * (altura or 46 * self.escala)))

    def avanzar(self, dt, mundo):
        # De a pasos cortos: si la compu se colgó un momento, no atraviesa un piso
        resta = entre(dt, 0, .25)
        while resta > 0:
            self._un_paso(min(resta, .016), mundo)
            resta -= .016

    def _un_paso(self, dt, mundo):
        self.t += dt * (1 if self.modo != "camina" else 2.4 if self.cita else self.ritmo)
        self.aplaste *= exp(-9 * dt)
        if self.aplaste < .01:
            self.aplaste = 0.0
        if self.modo == "agarrada":
            inclinada = entre(-.03 * self.vx / self.escala, -28, 28)
            self.giro += (inclinada - self.giro) * min(1, dt * 10)
        elif self.brinco:
            self._brincar(dt)
        elif self.modo == "aire":
            self._volar(dt, mundo)
        else:
            self._pasear(dt, mundo)

    def _pasear(self, dt, mundo):
        piso = next((p for p in mundo.pisos if abs(p.y - self.y) < 3 and p.a < self.x < p.b), None)
        if not piso:  # la ventana se cerró o se movió
            self.soltar(self.mira * 40 * self.escala, 0)
            self.vgiro = 0.0
            return
        self.y = piso.y
        if self.cita:
            return self._acudir(dt, piso)
        self.falta -= dt
        if self.falta <= 0:
            self._decidir(mundo)
        if self.modo == "camina":
            self._caminar(dt, piso, mundo)

    def _acudir(self, dt, piso):
        """Corre hasta su lugar; si queda en otro piso, se acerca lo que puede y pega un salto."""
        (x, otro), e = self.cita, self.escala
        mismo = abs(piso.y - otro.y) < 3 and piso.a < x < piso.b
        destino = x if mismo else entre(x, min(piso.a + BORDE * e, self.x), max(piso.b - BORDE * e, self.x))
        paso, falta = CORRE * e * dt, destino - self.x
        if abs(falta) > paso and (mismo or abs(x - self.x) > 260 * e):
            self.pasar("camina")
            self.mira = 1 if falta > 0 else -1
            self.x += self.mira * paso
        elif mismo:
            self.pasar("quieta")
            self.x, self.mira = x, 1  # en las escenas todos están dibujados mirando a la derecha
        else:
            cae = x
            if otro.y > self.y:  # para bajar no hace falta llegar de un salto: el resto lo corre
                cae = entre(self.x + entre(x - self.x, -350 * e, 350 * e), otro.a + BORDE * e, otro.b - BORDE * e)
            g, sube = GRAVEDAD * e, max(0, self.y - otro.y) + 70 * e
            baja = sube + otro.y - self.y
            self.pasar("aire")
            self.vy, self.giro, self.vgiro = -sqrt(2 * g * sube), 0.0, 0.0
            self.vx = (cae - self.x) / (sqrt(2 * sube / g) + sqrt(2 * baja / g))
            self.mira = 1 if cae >= self.x else -1
            self.brinco = cae, otro.y

    def _brincar(self, dt):
        """El salto hacia la cita: pasa por delante de todo y cae justo."""
        self.vy += GRAVEDAD * self.escala * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.vy > 0 and self.y >= self.brinco[1]:
            self.x, self.y = self.brinco
            self.aplaste = min(.3, self.vy / self.escala / 2600)
            self.vx, self.vy, self.brinco = 0.0, 0.0, None
            self.pasar("quieta")

    def _decidir(self, mundo):
        self.falta = 1.6 + self.azar() * 3.2
        if self.modo != "quieta":
            return self.pasar("quieta")
        self.pasar("camina")
        suerte = self.azar()
        if suerte < .35:
            self.mira = -self.mira
        elif suerte < .6:  # si hay una ventana arriba y llega, se sube
            alturas = [self.y - p.y for p in mundo.pisos if p.a < self.x < p.b and 10 < self.y - p.y < SALTO_MAXIMO * self.escala]
            if alturas:
                self.saltar(min(alturas) + 26 * self.escala)

    def _caminar(self, dt, piso, mundo):
        nueva = self.x + self.mira * self.paso * self.escala * dt
        borde, medio = BORDE * self.escala, MEDIO * self.escala
        if self.mira < 0:
            pared, vacio = nueva < mundo.izquierda + medio, nueva < piso.a + borde
        else:
            pared, vacio = nueva > mundo.derecha - medio, nueva > piso.b - borde
        if pared:
            self.mira = -self.mira
        elif not vacio:
            self.x = nueva
        elif piso.y < mundo.fondo - 3 and self.azar() < .25:  # a veces se tira
            self.soltar(self.mira * 170 * self.escala, -260 * self.escala)
            self.vgiro = 0.0
        else:
            self.mira = -self.mira

    def _volar(self, dt, mundo):
        e, antes = self.escala, self.y
        self.vy += GRAVEDAD * e * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.giro = (self.giro + self.vgiro * dt + 180) % 360 - 180
        izquierda, derecha = mundo.izquierda + MEDIO * e, mundo.derecha - MEDIO * e
        if not izquierda <= self.x <= derecha:
            self.mira = 1 if self.x < izquierda else -1
            self.vx = abs(self.vx) * REBOTE * self.mira
            self.vgiro *= -.7
            self.x = entre(self.x, izquierda, max(izquierda, derecha))
        cabeza = mundo.techo + ALTO * e
        if self.y < cabeza <= antes and self.vy < 0:
            self.y, self.vy = cabeza, -self.vy * REBOTE
        if self.vy <= 0:
            return
        toca = [p.y for p in mundo.pisos if antes <= p.y + 1 and self.y >= p.y and p.a < self.x < p.b]
        if not toca and self.y < mundo.fondo:
            return
        self.y = min(toca, default=mundo.fondo)
        self.golpe = max(self.golpe, self.vy / e)
        torcida = abs(self.giro) > 14
        if self.vy > 330 * e or torcida:  # si quedó torcida, da un saltito más para enderezarse
            self.aplaste = min(.42, self.vy / e / 2600)
            self.vy = -max(self.vy * REBOTE, 300 * e if torcida else 0)
            self.vx *= .78
            # Si es el último rebote, se endereza justo antes de tocar el piso
            vuelo = 2 * -self.vy / (GRAVEDAD * e)
            self.vgiro = self.vgiro * .5 if -self.vy > 330 * e else -self.giro / vuelo
        else:
            self.vx = self.vy = self.vgiro = self.giro = 0.0
            self.pasar("cae" if self.golpe > 620 else "quieta")
            self.falta = 2 if self.modo == "cae" else .8
