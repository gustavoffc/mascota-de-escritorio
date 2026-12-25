"""Lo que usan todas las escenas: tiempos, brazos, globos de texto y personajes que se pueden mover."""

from math import hypot, pi, sin

import elenco as e
from estilo import BUZO, BUZO2, G, L, PIEL, cabeza, f, l, media, mover, o, pelo_atras


# ---------- herramientas ----------

def clave(n, *puntos):
    """Valor en el cuadro n, pasando suave por los puntos (cuadro, valor)."""
    if n <= puntos[0][0]:
        return puntos[0][1]
    for (a, va), (b, vb) in zip(puntos, puntos[1:]):
        if n <= b:
            t = (n - a) / (b - a)
            return va + (vb - va) * t * t * (3 - 2 * t)
    return puntos[-1][1]


def onda(n, periodo, fase=0.0):
    return sin(2 * pi * (n / periodo + fase))


def cuerpo(s, sube=0.0, estira=0.0, giro=0.0, x=0.0):
    """Mueve un personaje entero apoyado en sus pies; `estira` negativo lo aplasta."""
    return mover(s, f"translate({148 + x:.1f} {274 - sube:.1f}) rotate({giro:.2f}) scale({1 - estira * .6:.3f} {1 + estira:.3f}) translate(-148 -274)")


def brazo(hombro, codo, mano, color=BUZO, tono=BUZO2, ancho=14.0):
    """Una manga que va del hombro a la mano, abierta en el hombro para unirse al cuerpo."""
    def normal(p, q, largo):
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = hypot(dx, dy) or 1
        return -dy / d * largo, dx / d * largo, dx / d, dy / d
    ax, ay, *_ = normal(hombro, codo, ancho)
    bx, by, *_ = normal(hombro, mano, ancho * .95)
    cx, cy, ux, uy = normal(codo, mano, ancho * .85)
    (hx, hy), (kx, ky), (mx, my) = hombro, codo, mano
    px, py = mx - ux * 9, my - uy * 9  # el puño queda antes de la mano
    d = (f"M{hx+ax:.1f},{hy+ay:.1f} Q{kx+bx:.1f},{ky+by:.1f} {px+cx:.1f},{py+cy:.1f} "
         f"Q{px+ux*7:.1f},{py+uy*7:.1f} {px-cx:.1f},{py-cy:.1f} Q{kx-bx:.1f},{ky-by:.1f} {hx-ax:.1f},{hy-ay:.1f}")
    qx, qy = px - ux * 4, py - uy * 4
    return (o(mx, my, 9.5, 8.5, PIEL, L, 4.2) + f(d, color, "none", 0) + l(d, L, G)
            + l(f"M{qx+cx*.8:.1f},{qy+cy*.8:.1f} Q{qx+ux*6:.1f},{qy+uy*6:.1f} {qx-cx*.8:.1f},{qy-cy*.8:.1f}", tono, 4.6))


def dice(n, desde, hasta):
    """Tamaño de un globo que aparece con un rebote y se va."""
    return clave(n, (desde, 0), (desde + 3, 1.1), (desde + 5, 1), (hasta - 3, 1), (hasta, 0))


def globo(texto, x, y, ancho, lado=1, crece=1.0, dentro=""):
    """Un globo de historieta; `dentro` es un dibujo para acompañar o reemplazar el texto."""
    if crece <= 0.05:
        return ""
    a = ancho / 2
    forma = (f"M{-a},-22 C{-a},-34 {a},-34 {a},-20 C{a+7},-8 {a+5},14 {a-6},20 C{a*.5},26 {lado*30+8},25 {lado*30+8},24 L{lado*34},44 L{lado*30-12},25 "
             f"C{-a*.5},26 {-a+6},25 {-a+2},18 C{-a-7},8 {-a-6},-12 {-a},-22Z")
    return mover(f(forma, "#fff", L, 4.2) + f'<text x="0" y="8" text-anchor="middle" font-family="Segoe Print" font-weight="700" font-size="25" fill="{L}">{texto}</text>' + dentro,
                 f"translate({x} {y}) scale({crece:.2f})")


def corazon(x, y, s):
    return mover(f("M0,8 C-14,-2 -9,-12 -3,-10 C-1,-9 0,-7 0,-5 C0,-7 1,-9 3,-10 C9,-12 14,-2 0,8Z", "#ff7d95", L, 2.6), f"translate({x:.1f} {y:.1f}) scale({s:.2f})") if s > .05 else ""


def gota(x, y, s=1.0):
    return mover(f("M0,-11 C7,-2 8,3 8,6 A8,8 0 0 1 -8,6 C-8,3 -7,-2 0,-11Z", "#a9e2fa", "#5fa9d3", 2.8) + o(-2.5, 5, 2, 3, "#fff"), f"translate({x:.1f} {y:.1f}) scale({s:.2f})") if s > .05 else ""


def nube(x, y, s=1.0):
    """Una bocanada: suspiro o bronca."""
    return mover(o(0, 0, 12, 9, "#fff", L, 3.4) + o(13, -4, 9, 7, "#fff", L, 3.4) + o(6, -1, 10, 7, "#fff"), f"translate({x:.1f} {y:.1f}) scale({s:.2f})") if s > .05 else ""


def zeta(n, x, y, periodo=28, lado=1):
    """Las zetas que suben mientras alguien duerme."""
    dibujo = ""
    for k in (0, periodo // 2):
        t = (n + k) % periodo / periodo
        tam = clave(t, (0, 0), (.3, 1), (.75, .9), (1, 0))
        if tam > .08:
            dibujo += mover(l("M-7,-8 H7 L-7,8 H7", L, 8) + l("M-7,-8 H7 L-7,8 H7", "#b7abf5", 4), f"translate({x + lado * (t * 22 + 4 * sin(t * 9)):.1f} {y - t * 46:.1f}) scale({tam:.2f})")
    return dibujo


def pila(nivel, prende=True):
    """La batería que se ve dentro del globo."""
    color = "#ef5b5b" if nivel < .25 else "#ffcf5c" if nivel < .6 else "#79c267"
    return (f("M-28,-13 Q0,-15 26,-13 Q28,0 26,13 Q0,15 -28,13 Q-30,0 -28,-13Z", "#fff", L, 4) + f("M29,-6 L35,-5 L35,5 L29,6Z", L, L, 2)
            + (f(f"M-23,-8 H{-23 + 44 * max(nivel, .1):.1f} V8 H-23Z", color, color, 2) if prende else ""))


# ---------- personajes con los brazos sueltos ----------
# Los brazos se dan como (codo, mano), en ese orden: izquierdo y derecho de la pantalla.

def komugi(ojos, boca, izq, der, giro=0.0, extra="", ceja=0, adelante="", panza=0.0, piernas=None, pelo=None, mechones=0.0, mira=0.0):
    k = panza
    torso = (f(f"M118,180 C{104-34*k:.1f},{196-2*k:.1f} {97-44*k:.1f},222 {98-26*k:.1f},{242+6*k:.1f} Q148,{256+11*k:.1f} {200+26*k:.1f},{242+6*k:.1f} C{201+44*k:.1f},222 {194+34*k:.1f},{196-2*k:.1f} 180,180Z", BUZO)
             + l(f"M{100-25*k:.1f},{237+6*k:.1f} Q148,{250+11*k:.1f} {198+25*k:.1f},{237+6*k:.1f}", BUZO2, 5))
    if k > .3:
        torso += l(f"M{104-26*k:.1f},206 Q{98-34*k:.1f},216 {99-34*k:.1f},226", "#ddd2fb", 5)
    return ((pelo or pelo_atras()) + (piernas or media(130, 272, 4) + media(167, 272, -4)) + torso + brazo((120 - 6 * k, 199), *izq)
            + mover(cabeza(ojos, boca, extra, ceja, mechones, mira), f"rotate({giro:.2f} 148 186)") + adelante + brazo((177 + 6 * k, 199), *der))


def brazos_raika(izq, der):
    return brazo((120, 200), *izq, e.Z1, e.ROSA), brazo((178, 200), *der, e.Z1, e.ROSA)


ABAJO = ((100, 226), (97, 249)), ((198, 226), (201, 249))
ARRIBA = ((84, 214), (62, 184)), ((212, 214), (234, 184))


def raika(gesto, brazos, giro=0.0, cola=0.0, abre=0.0, mirada=0.0, tiembla=0.0, sentada=False, piernas=None):
    """`cola` mueve las dos coletas para el mismo lado; `abre` las separa del cuerpo."""
    espejo = "translate(296 0) scale(-1 1)"
    if sentada:
        torso = (f("M112,184 C98,202 90,226 92,250 Q148,266 206,250 C208,226 198,202 186,184Z", e.Z1) + f("M134,186 L131,253 Q148,257 167,253 L164,186Z", "#f5f1ff", L, 3.6)
                 + e.pierna_rayada(106, 268, 58) + e.pierna_rayada(192, 268, -58))
        piernas = piernas or ""
    else:
        torso = (f("M118,180 C104,196 95,218 95,238 Q148,254 203,238 C202,218 194,196 180,180Z", e.Z1) + f("M134,186 L132,246 Q148,249 166,246 L164,186Z", "#f5f1ff", L, 3.6)
                 + l("M97,233 Q114,240 130,242 M168,242 Q186,240 201,233", e.ROSA, 5))
        piernas = piernas or e.pierna_rayada(124, 270, 10) + e.pierna_rayada(174, 270, -10)
    return (mover(e.coleta(), f"rotate({5 + cola + abre:.1f} 74 70)") + mover(mover(e.coleta(), f"rotate({5 - cola + abre:.1f} 74 70)"), espejo) + piernas + torso
            + mover(e.raika_cabeza(gesto, mirada), f"translate({tiembla:.1f} {-abs(tiembla) * .4:.1f}) rotate({giro:.1f} 148 186)") + brazos)


def festeja(quien, alto):
    """Brazos de Komugi o Raika: 0 abajo, 1 arriba."""
    abajo = ABAJO if quien == "raika" else (((98, 214), (90, 238)), ((200, 214), (208, 238)))
    return tuple(tuple((a[0] + (b[0] - a[0]) * alto, a[1] + (b[1] - a[1]) * alto) for a, b in zip(x, y)) for x, y in zip(abajo, ARRIBA))
