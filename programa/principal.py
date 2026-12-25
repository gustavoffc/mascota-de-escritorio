"""Junta todo: quién está en pantalla, qué se hace con el mouse y cada cuánto se redibuja."""

from math import hypot
from time import perf_counter

from . import escritorio, frases, sentidos, ventana
from .ajustes import NOMBRES, TAMAÑOS, Ajustes
from .cuerpo import ALTO, Cuerpo
from .culpable import Detective, tranquilo
from .director import ESCENAS, SIN_NADIE, UNIDAD, Director, buscar_lugar, sigue_en_pie
from .dibujos import Album
from .globo import Globo

MEMORIA_DEL_TIRO = .09
# Cada cuántos segundos hace falta moverla
PAUSAS = {"agarrada": .01, "aire": .01, "camina": .03, "cae": .06, "quieta": .16}


class Agarre:
    """El puntero en los últimos instantes, para saber con qué fuerza se la lanza."""

    def __init__(self, cuerpo, punto, ahora):
        self.dx, self.dy = punto[0] - cuerpo.x, punto[1] - cuerpo.y
        self.inicio, self.movida, self.en_el_aire = punto, False, cuerpo.modo == "aire"
        self.rastro = [(ahora, *punto)]

    def seguir(self, punto, ahora):
        self.movida = self.movida or hypot(punto[0] - self.inicio[0], punto[1] - self.inicio[1]) > 6
        self.rastro.append((ahora, *punto))
        while len(self.rastro) > 2 and ahora - self.rastro[0][0] > MEMORIA_DEL_TIRO:
            del self.rastro[0]

    def velocidad(self):
        (t0, x0, y0), (t1, x1, y1) = self.rastro[0], self.rastro[-1]
        tiempo = max(.016, t1 - t0)
        return (x1 - x0) / tiempo, (y1 - y0) / tiempo


class Mascota:
    def __init__(self, quien, x, y, tamaño):
        self.quien, self.album, self.ventana = quien, Album(quien), ventana.Ventana()
        self.cuerpo = Cuerpo(quien, x, y, tamaño * escritorio.aumento(x, y))
        self.agarre = self.dibujada = self.lugar = None
        self.esquina = (0, 0)

    def agarrar(self, punto, ahora):
        self.agarre = Agarre(self.cuerpo, punto, ahora)
        self.cuerpo.esperar()
        self.ventana.al_frente()

    def soltar(self, punto, ahora):
        """Devuelve `True` si no la movieron: fue un clic."""
        agarre, self.agarre = self.agarre, None
        if not agarre:
            return False
        agarre.seguir(punto, ahora)
        if agarre.movida:
            self.cuerpo.soltar(*agarre.velocidad())
        elif agarre.en_el_aire:
            self.cuerpo.soltar(0, 0)
        else:
            self.cuerpo.saltar()
            return True
        return False

    def avanzar(self, dt, punto, ahora, mundo):
        c = self.cuerpo
        if self.agarre:
            self.agarre.seguir(punto, ahora)
            if self.agarre.movida:
                c.agarrar()
                c.vx = self.agarre.velocidad()[0]
                c.x, c.y = punto[0] - self.agarre.dx, punto[1] - self.agarre.dy
        c.avanzar(dt, mundo)

    def dibujar(self):
        c = self.cuerpo
        cual = self.album.cual(c.modo, c.t)
        pose = cual, c.escala, c.mira, round(c.giro), round(c.aplaste * 50) / 50
        x, y = round(c.x), round(c.y)
        if pose != self.dibujada:
            (izquierda, arriba, ancho, alto), matriz, exacto = self.album.ubicar(*pose)
            _, _, *medida, puntos = self.album.abrir(cual)
            self.ventana.mostrar(x + izquierda, y + arriba, ancho, alto, puntos, medida, matriz, exacto)
            self.dibujada, self.esquina = pose, (izquierda, arriba)
        elif self.lugar != (x, y):
            self.ventana.mover(x + self.esquina[0], y + self.esquina[1])
        self.lugar = x, y

    def pausa(self):
        if self.agarre:
            return .01
        return .016 if self.cuerpo.aplaste else PAUSAS[self.cuerpo.modo]


class Funcion:
    """Una escena: primero corren a juntarse y después actúan todos en una sola ventana."""

    def __init__(self, nombre, actores, x, piso, ahora, a_pedido):
        self.nombre, self.actores, self.piso, self.a_pedido = nombre, actores, piso, a_pedido
        self.x, self.y, self.escala = round(x), round(piso.y), actores[0].cuerpo.escala
        self.vence, self.album, self.t, self.cual = ahora + 12, None, 0.0, None
        for m in actores:
            m.cuerpo.ir(self.lugar(m), piso)

    def lugar(self, m):
        return self.x + round(ESCENAS[self.nombre].lugares[m.quien] * UNIDAD * self.escala)

    def dibujar(self, telon):
        """Muestra el cuadro que toca. Devuelve `False` cuando ya no quedan."""
        n, largo = int(self.t * self.album.cps), len(self.album.orden)
        duermen = self.nombre == "sin-nadie"
        if n >= largo * ESCENAS[self.nombre].vueltas and (self.a_pedido or not duermen):
            return False
        cual = self.album.orden[(n - n % 2 if duermen else n) % largo]  # dormidos, con la mitad de los cuadros alcanza
        if cual != self.cual:
            self.cual = cual
            (izquierda, arriba, ancho, alto), matriz, exacto = self.album.ubicar(cual, self.escala)
            _, _, *medida, puntos = self.album.abrir(cual)
            telon.mostrar(self.x + izquierda, self.y + arriba, ancho, alto, puntos, medida, matriz, exacto)
        return True


class Programa:
    def __init__(self, ajustes):
        self.ajustes, self.mascotas, self.puntero = ajustes, [], ventana.puntero
        self.mundo = escritorio.mirar(1)
        self.acomodar()
        self.icono = ventana.Icono(self.mascotas[0].album)
        self.telon, self.funcion, self.en_la_mano = ventana.Ventana(), None, None
        self.antes = self.proximo_cuadro = self.ocultas_desde = perf_counter()
        self.director, self.detective = Director(self.antes), Detective()
        self.globo, self.avisadas = Globo(), set()  # de qué problemas ya avisaron que se les puede preguntar
        self.proxima_mirada = self.proxima_lectura = 0
        self.ocultas = self.apagada = False
        self.area = self.actuaba = None

    def acomodar(self):
        """Hace entrar y salir mascotas hasta que estén las elegidas."""
        for m in self.mascotas[:]:
            if m.quien not in self.ajustes.presentes:
                if self.globo.quien is m:
                    self.globo.callar()
                m.ventana.cerrar()
                self.mascotas.remove(m)
        estan = {m.quien for m in self.mascotas}
        izquierda, _, derecha, _ = escritorio.areas_de_trabajo()[0]
        for n, quien in enumerate(NOMBRES):
            if quien in self.ajustes.presentes and quien not in estan:
                x = izquierda + (derecha - izquierda) * (.18 + .16 * n)
                self.mascotas.append(Mascota(quien, x, self.mundo.techo + ALTO * 1.8, TAMAÑOS[self.ajustes.tamaño]))

    def mirar_escritorio(self):
        self.mundo = escritorio.mirar(max(m.cuerpo.escala for m in self.mascotas))
        for m in self.mascotas:
            m.cuerpo.escala = TAMAÑOS[self.ajustes.tamaño] * escritorio.aumento(m.cuerpo.x, m.cuerpo.y)
        f = self.funcion
        if f and (f.actores[0].cuerpo.escala != f.escala or not sigue_en_pie(f.nombre, f.x, f.piso, self.mundo, f.escala)):
            self.terminar(completa=False)

    def convocar(self, nombre, ahora, a_pedido=False):
        """Los llama a actuar, si están todos y hay dónde."""
        self.terminar(completa=False)
        actores = [m for quien in ESCENAS[nombre].lugares for m in self.mascotas if m.quien == quien]
        lugar = None
        if len(actores) == len(ESCENAS[nombre].lugares) and not any(m.agarre for m in actores):
            lugar = buscar_lugar(nombre, self.mundo, actores[0].cuerpo.escala, {m.quien: (m.cuerpo.x, m.cuerpo.y) for m in actores})
        if lugar:
            if self.globo.quien in actores:
                self.globo.callar()
            self.funcion = Funcion(nombre, actores, *lugar, ahora, a_pedido)
        else:
            self.director.termino(nombre, ahora, completa=False)

    def decir(self, m, renglones, ahora):
        c = m.cuerpo
        areas = escritorio.areas_de_trabajo()
        self.area = next((a for a in areas if a[0] <= c.x < a[2] and a[1] <= c.y <= a[3]), areas[0])
        self.globo.decir(m, renglones, escritorio.aumento(c.x, c.y), ahora)

    def contestar(self, m, ahora, escena=None):
        """Le hicieron clic: cuenta quién tiene la culpa, o que está todo bien. Si ya estaba hablando de eso, se calla."""
        tema = self.detective.preguntar(self.director.activas(), ahora, escena)
        if self.globo.quien is m and (not tema or tema[0] == self.globo.tema):
            return self.globo.callar()
        if tema:
            self.decir(m, frases.culpa(m.quien, *tema), ahora)
            if self.director.umbrales[tema[0]].activo:
                self.director.termino(tema[0], ahora)  # ya te lo dijeron: no hace falta actuarlo enseguida
                self.avisadas.add(tema[0])
        else:
            self.decir(m, frases.bien(m.quien, tranquilo(sentidos.memoria_total())), ahora)
        self.globo.tema = tema and tema[0]

    def invitar(self, f, ahora):
        """La primera vez que algo anda mal, después de actuarlo avisan que se les puede preguntar."""
        caso = self.detective.casos.get(f.nombre)
        if f.nombre in self.director.activas() and f.nombre not in self.avisadas and caso and caso.claro:
            self.avisadas.add(f.nombre)
            self.decir(f.actores[0], frases.INVITA, ahora)
            self.globo.tema = "invitación"

    def terminar(self, completa=True, agarrada=False):
        """Cada uno sigue con lo suyo desde donde estaba actuando."""
        f, self.funcion = self.funcion, None
        if not f:
            return
        for m in f.actores:
            if f.album:
                m.cuerpo.x, m.cuerpo.y, m.cuerpo.mira = f.lugar(m), f.y, 1
                m.dibujada = None
                m.dibujar()
            m.cuerpo.liberar()
        if f.album:
            f.album.cerrar()
            self.telon.vaciar() if agarrada else self.telon.ver(False)
        self.director.termino(f.nombre, perf_counter(), completa)

    def actuar(self, dt, ahora):
        f = self.funcion
        if not f:
            if self.globo.quien:  # primero termina de hablar
                return
            nombre = self.director.elegir(ahora, [m.quien for m in self.mascotas if not m.agarre])
            if nombre:
                self.convocar(nombre, ahora)
        elif not f.album:
            volviste = f.nombre == "sin-nadie" and not f.a_pedido and not self.director.solos
            if volviste or ahora > f.vence or any(m.agarre for m in f.actores):
                self.terminar(completa=False)
            elif all(m.cuerpo.llego for m in f.actores):
                f.album = Album(f.nombre, de_a_poco=True)
                f.dibujar(self.telon)
                for m in f.actores:
                    m.ventana.ver(False)
        else:
            f.t += dt
            if f.nombre == "sin-nadie" and not f.a_pedido and not self.director.solos:
                self.terminar()
                for m in f.actores:  # volviste: se despiertan de un salto
                    m.cuerpo.saltar()
            elif not f.dibujar(self.telon):
                self.terminar()
                self.invitar(f, ahora)

    def atender(self, que, donde):
        """Devuelve `False` si hay que cerrar el programa."""
        m = next((m for m in self.mascotas if m.ventana.id == donde), None)
        if que == "agarrar" and donde == self.telon.id and self.funcion:
            # Agarraron a uno en plena escena: se corta y queda ese en la mano
            punto = self.puntero()
            m = self.en_la_mano = min(self.funcion.actores, key=lambda m: abs(self.funcion.lugar(m) - punto[0]))
            self.actuaba = self.funcion.nombre
            self.terminar(completa=False, agarrada=True)
            m.agarrar(punto, perf_counter())
        elif que == "soltar" and donde == self.telon.id and self.en_la_mano:
            m, self.en_la_mano = self.en_la_mano, None
            if m.soltar(self.puntero(), perf_counter()):
                self.contestar(m, perf_counter(), self.actuaba)
            self.telon.ver(False)
        elif que == "agarrar" and m:
            m.agarrar(self.puntero(), perf_counter())
        elif que == "soltar" and m:
            if m.soltar(self.puntero(), perf_counter()):
                self.contestar(m, perf_counter())
        elif que == "agarrar" and donde == self.globo.ventana.id:
            self.globo.callar()
        elif que == "menu":
            return self.menu(donde)
        elif que == "barra nueva" and donde == self.icono.ventana:
            self.icono.poner()
        elif que.startswith("pantalla"):
            self.apagada = que == "pantalla apagada"
        return que != "cerrar"

    def menu(self, donde):
        a = self.ajustes
        escenas = {e.titulo: n for n, e in ESCENAS.items()}
        actuar = [(t, False if ESCENAS[n].lugares.keys() <= set(a.presentes) else None) for t, n in escenas.items()]
        elegido = ventana.menu(donde, [(nombre, quien in a.presentes) for quien, nombre in NOMBRES.items()] + [None]
                               + [(t, t == a.tamaño) for t in TAMAÑOS] + [None, ("Que actúen", actuar), None, ("Cerrar", False)])
        if elegido in escenas:
            self.convocar(escenas[elegido], perf_counter(), a_pedido=True)
            return True
        if elegido:
            self.terminar(completa=False)
        if elegido in TAMAÑOS:
            a.tamaño = elegido
        elif elegido and elegido != "Cerrar":
            a.alternar(elegido.lower())
        if elegido and elegido != "Cerrar":
            a.guardar()
            self.acomodar()
            self.mirar_escritorio()
        return elegido != "Cerrar"

    def cuadro(self):
        """Una vuelta: espera, atiende y mueve. Devuelve `False` cuando hay que terminar."""
        for evento in ventana.esperar(self.proximo_cuadro - perf_counter()):
            if not self.atender(*evento):
                return False
        ahora = perf_counter()
        if ahora < self.proximo_cuadro - .002:  # lo despertó el mouse antes de tiempo
            return True
        if ahora >= self.proxima_mirada:
            self.proxima_mirada, antes = ahora + .15, self.ocultas
            self.ocultas = escritorio.pantalla_completa()
            if not self.ocultas:
                self.mirar_escritorio()
            if antes != self.ocultas:
                self.terminar(completa=False)
                self.globo.callar()
                for m in self.mascotas:
                    m.ventana.ver(not self.ocultas)
                if not self.ocultas:
                    self.director.volver(ahora - self.ocultas_desde)
                self.ocultas_desde = ahora
            self.director.solos = sentidos.quieta() >= SIN_NADIE
        if ahora >= self.proxima_lectura:
            self.proxima_lectura = ahora + 5
            lectura = sentidos.leer()
            self.director.sentir(lectura)
            activas = self.director.activas()
            self.avisadas.intersection_update(activas)
            self.detective.mirar(self.director.sospechas(), activas, lectura, sentidos.memoria_total(), sentidos.mas_caliente, ahora)
        dt, self.antes = ahora - self.antes, ahora
        if self.ocultas or self.apagada:
            self.proximo_cuadro = ahora + 1
            return True
        self.actuar(dt, ahora)
        actuan = self.funcion.actores if self.funcion and self.funcion.album else []
        punto, habla = self.puntero(), self.globo.quien
        if habla and habla.cuerpo.modo == "agarrada":
            self.globo.callar()
        elif habla:
            habla.cuerpo.parar()
        for m in self.mascotas:
            if m not in actuan:
                m.avanzar(dt, punto, ahora, self.mundo)
                m.dibujar()
        self.globo.seguir(ahora, self.area)
        pausas = [m.pausa() for m in self.mascotas if m not in actuan] + [1 / 12] * bool(actuan) + [self.globo.pausa] * bool(self.globo.quien)
        self.proximo_cuadro = ahora + min(pausas)
        return True

    def cerrar(self):
        self.terminar()
        self.telon.cerrar()
        self.globo.cerrar()
        for m in self.mascotas:
            m.ventana.cerrar()
        self.icono.cerrar()


def correr():
    if not ventana.preparar():
        return
    programa = Programa(Ajustes.leer())
    try:
        while programa.cuadro():
            pass
    finally:
        programa.cerrar()
