"""Cómo camina, cuelga, vuela y cae cada uno. Los cuatro movimientos van seguidos en la misma hoja."""

from math import cos, pi, sin

import elenco as e
from estilo import G, L, f, l, media, mover, o, pelo_atras
from movimiento import (ABAJO, brazo, brazos_raika, clave, cuerpo, festeja, gota, komugi as komugi_pie, nube, onda, raika as raika_pie)

# (desde, hasta): los tres primeros se repiten; caer pasa una vez y termina en «quieta»
TRAMOS = {"camina": (0, 12), "agarrada": (12, 24), "vuela": (24, 36), "cae": (36, 60), "quieta": (54, 60)}
CUADROS = 60


def en_el_aire(s):
    """Sin la sombra que cada uno trae en los pies."""
    return s.replace(e.sombra(), "")


def pasos(n, dibujo, xs, amplitud=22.0, alza=10.0, cadera=236):
    """Las dos piernas caminando hacia la derecha: el pie se levanta solo cuando va para adelante."""
    piernas = ""
    for x, fase in zip(xs, (0, pi)):
        a = 2 * pi * n / 12 + fase
        piernas += mover(dibujo(x), f"translate(0 {-max(0, -cos(a)) * alza:.1f}) rotate({amplitud * sin(a):.1f} {x} {cadera})")
    return piernas


def colgando(dibujo, xs, angulos, cadera=236, baja=4):
    return "".join(mover(dibujo(x), f"translate(0 {baja}) rotate({a:.1f} {x} {cadera})") for x, a in zip(xs, angulos))


def pendulo(s, n, amplitud=5.0):
    """Todo el cuerpo se hamaca desde donde lo tienen agarrado."""
    return mover(s, f"rotate({amplitud * onda(n, 12):.1f} 148 0)")


def golpe(k):
    """Cuánto se aplasta al tocar el piso, cuadro por cuadro."""
    return clave(k, (0, -.26), (1, -.34), (3, -.2), (5, .07), (7, -.06), (9, 0))


def estrellas(k, desde, hasta):
    """Las que dan vueltas alrededor de la cabeza."""
    if not desde <= k < hasta:
        return ""
    dibujo = ""
    for j in range(3):
        a = 2 * pi * (k / 9 + j / 3)
        dibujo += mover(f("M0,-11 L3.4,-3.6 L11,-3 L5,2 L7,10 L0,5.600 L-7,10 L-5,2 L-11,-3 L-3.400,-3.600Z", "#ffcf5c", L, 3), f"translate({148 + 96 * cos(a):.0f} {26 + 15 * sin(a):.0f}) scale({1 + .2 * sin(a):.2f})")
    return dibujo


def polvo(k):
    return "".join(nube(148 + lado * (84 + k * 9), 266 - k * 2, clave(k, (0, .7), (2, 1.2), (6, 0))) for lado in (-1, 1)) if k < 6 else ""


# ---------- Komugi: todo le divierte ----------

def komugi(n):
    a = 2 * pi * n / 12
    zapato = lambda x: media(x, 272, 0)
    if n < 12:
        s = 13 * sin(a)
        c = komugi_pie("abiertos", "gatito", ((99, 222), (92 + s, 243 - abs(s) * .3)), ((199, 222), (205 + s, 243 - abs(s) * .3)), giro=3 + 1.5 * sin(2 * a),
                       piernas=pasos(n, zapato, (131, 166)), pelo=mover(pelo_atras(), f"rotate({3 + 2 * sin(2 * a):.1f} 148 90)"), mechones=0, mira=4)
        return e.sombra(96) + cuerpo(c, abs(cos(a)) * 7, .02 * cos(2 * a), 2)
    if n < 24:
        p = onda(n, 6)
        c = komugi_pie("abiertos", "grito", ((92, 212), (74, 178 + p * 5)), ((205, 212), (223, 178 - p * 5)), ceja=3, piernas=colgando(zapato, (131, 166), (26 * p, 26 * p)))
        return pendulo(cuerpo(c, estira=.04), n)
    if n < 36:
        p = onda(n, 6)
        c = komugi_pie("susto", "grito", ((84, 200), (56, 188 + p * 12)), ((212, 200), (240, 188 - p * 12)), ceja=5, piernas=colgando(zapato, (131, 166), (24 + 8 * p, -24 + 8 * p), baja=0),
                       pelo=mover(pelo_atras(True), f"rotate({p * 2:.1f} 148 120)"), mechones=138 + p * 5)
        return cuerpo(c, estira=.05)
    k = n - 36
    abre = clave(k, (0, 1), (4, .7), (9, 0))
    manos = ((100 - 14 * abre, 220), (92 - 30 * abre, 243 - 12 * abre)), ((198 + 14 * abre, 220), (205 + 30 * abre, 243 - 12 * abre))
    if k < 3:
        c = komugi_pie("susto", "grito", *manos)
    elif k < 14:
        c = komugi_pie("mareados", "uff" if k < 10 else "gatito", *manos, giro=5 * onda(k, 8), mira=k * 40)
    else:
        c = komugi_pie("felices" if k < 18 else "abiertos", "grito" if k < 18 else "gatito", *manos)
    return e.sombra(100) + polvo(k) + cuerpo(c, clave(k, (13, 0), (15, 12), (17, 0)), golpe(k)) + estrellas(k, 3, 13)


# ---------- Nemu: ni volando suelta el sueño ----------

def nemu_pie(gesto, izq, der, piernas, giro=6.0, mira=0.0, adelante="", detras=""):
    c = (f("M112,182 C100,200 95,222 96,241 Q148,256 201,241 C202,222 196,200 186,182Z", e.CAMPERA) + l("M98,236 Q148,250 199,236", e.CAMPERA2, 5))
    capucha = f("M98,184 C104,206 130,212 148,204 C166,212 192,206 198,184 C180,192 116,192 98,184Z", e.CAMPERA2)
    return (detras + piernas + c + mover(e.nemu_cabeza(gesto, 0, mira), f"rotate({giro:.1f} 148 186)") + capucha + adelante
            + brazo((116, 204), *izq, e.CAMPERA, e.CAMPERA2) + brazo((181, 204), *der, e.CAMPERA, e.CAMPERA2))


def pantalon(x):
    return mover(f("M-13,-42 L-12,-4 H12 L13,-42Z", "#6d6a94") + f("M-12,-7 C-17,0 -17,8 -13,10 L16,10 C19,6 16,-2 11,-7 Q0,-3 -12,-7Z", "#fff") + l("M-13,7 H15", "#8fbd57", 3.4), f"translate({x} 270)")


def nemu(n):
    a = 2 * pi * n / 12
    if n < 12:  # arrastra los pies, con el termo bajo el brazo
        c = nemu_pie("sueño", ((78, 224), (108, 244)), ((206, 226), (212, 236)), pasos(n, pantalon, (128, 170), 15, 3), giro=9 + 2.5 * sin(a), mira=4,
                     adelante=e.termo(92, 226 + 1.5 * cos(2 * a), 14) + e.mate(218, 226 + 1.5 * cos(2 * a), 4))
        return e.sombra(96) + cuerpo(c, abs(cos(a)) * 2.5, .012 * cos(2 * a), 3 + sin(a))
    if n < 24:  # cuelga como un trapo y no le importa
        p = onda(n, 12, -.12)
        c = nemu_pie("sueño", ((92, 226), (86 + p * 6, 252)), ((206, 226), (212 + p * 6, 250)), colgando(pantalon, (128, 170), (p * 12, p * 12)), giro=10 + p * 2,
                     adelante=e.termo(84 + p * 6, 250, p * 8) + e.mate(218 + p * 6, 240, p * 8))
        return pendulo(cuerpo(c, estira=.05), n, 6)
    if n < 36:  # el mate y el termo vuelan alrededor
        p = onda(n, 6)
        def orbita(fase):
            b = 2 * pi * (n / 12 + fase)
            return 148 + 158 * cos(b), 150 + 62 * sin(b), sin(b) > 0
        (tx, ty, ta), (mx, my, ma) = orbita(0), orbita(.5)
        cosas = [(ta, mover(e.termo(0, 10, n * 30), f"translate({tx:.0f} {ty:.0f}) scale(.8)")), (ma, mover(e.mate(0, 0, -n * 30), f"translate({mx:.0f} {my:.0f})"))]
        c = nemu_pie("sobresalto", ((86, 206), (62, 190 + p * 9)), ((210, 206), (234, 190 - p * 9)), colgando(pantalon, (128, 170), (20 + p * 8, -20 + p * 8), baja=0), giro=0)
        return "".join(s for ad, s in cosas if not ad) + cuerpo(c, estira=.04) + "".join(s for ad, s in cosas if ad)
    k = n - 36  # cae sentado y ataja el mate
    ataja = k >= 8
    mano = clave(k, (3, 0), (6, 1), (8, 1), (12, 0))
    my = clave(k, (0, -90), (8, 170), (12, 222)) if k < 12 else 222
    mx = clave(k, (0, 230), (8, 214), (12, 144))
    derecha = None
    if k < 12:
        derecha = e.mate(mx, my, clave(k, (0, -300), (8, 0))) + brazo((182, 206), (206, 226 - 12 * mano), (168 + 50 * mano, 224 - 48 * mano), e.CAMPERA, e.CAMPERA2)
    q = e.nemu("sobresalto" if k < 9 else "sueño", clave(k, (0, 0), (9, 0), (13, 7), (16, 4)), 0, derecha=derecha, termo_x=250 if k >= 6 else 0)
    cae = mover(e.termo(250, clave(k, (0, -110), (6, 238)), clave(k, (0, -120), (6, 6))), "") if k < 6 else ""
    return polvo(k) + cuerpo(q, estira=golpe(k) + (clave(k, (8, 0), (9, -.05), (11, 0)) if ataja else 0)) + cae


# ---------- Raika: camina como si fuera la dueña ----------

def raika(n):
    a = 2 * pi * n / 12
    bota = lambda x: e.pierna_rayada(x, 270, 0)
    if n < 12:
        s = 24 * sin(a)
        brazos = "".join(brazos_raika(((94, 222), (96 + s, 240 - abs(s) * .5)), ((202, 222), (201 + s, 240 - abs(s) * .5))))
        c = raika_pie("canchera", brazos, giro=3 + 2 * sin(2 * a), cola=5 + 5 * sin(2 * a), mirada=4, piernas=pasos(n, bota, (126, 171), 28, 14))
        return e.sombra(96) + cuerpo(c, abs(cos(a)) * 9, .03 * cos(2 * a), 3)
    if n < 24:  # patalea
        p = onda(n, 4, .125)
        brazos = "".join(brazos_raika(((88, 206), (68, 182 + p * 16)), ((210, 206), (230, 182 - p * 16))))
        c = raika_pie("furia", brazos, tiembla=2.4 * p, cola=3 * p, abre=8, piernas=colgando(bota, (126, 171), (34 * p, 34 * p)))
        humo = "".join(mover(nube(120 + (n % 6) * 6, 66 - (n % 6) * 3, .85), f"translate(148 0) scale({lado} 1)") for lado in (-1, 1)) if n % 6 < 4 else ""
        return pendulo(cuerpo(c, estira=.03), n, 4) + humo
    if n < 36:  # le encanta la velocidad
        p = onda(n, 6)
        brazos = "".join(brazos_raika(*festeja("raika", 1 + .12 * p)))
        c = raika_pie("canchera", brazos, cola=4 * p, abre=116 + 4 * p, piernas=colgando(bota, (126, 171), (26 + 6 * p, -26 + 6 * p), baja=0))
        return cuerpo(c, estira=.05)
    k = n - 36
    alto = clave(k, (0, 1), (4, .5), (8, 0), (13, 0), (15, 1), (16, 1), (18, 0))
    sacude = 5 * (-1) ** k if 10 <= k < 13 else 0
    gesto = "furia" if k < 3 else "mareada" if k < 10 else "dormida" if k < 13 else "canchera"
    c = raika_pie(gesto, "".join(brazos_raika(*festeja("raika", alto))), giro=(5 * onda(k, 8) if 3 <= k < 10 else 0) + sacude, cola=sacude * 2, abre=118 if k < 3 else clave(k, (3, 22), (7, 0)), mirada=k * 40 if gesto == "mareada" else 0)
    return e.sombra(100) + polvo(k) + cuerpo(c, clave(k, (13, 0), (15, 14), (17, 0)), golpe(k)) + estrellas(k, 3, 10)


# ---------- Mikan: le da lo mismo ----------

def mikan(n):
    a = 2 * pi * n / 12
    if n < 12:  # se bambolea
        pies = ((5 * cos(a), -max(0, sin(a)) * 13), (5 * cos(a + pi), -max(0, -sin(a)) * 13))
        return cuerpo(e.mikan("nada", [(146 - 3 * sin(a), abs(cos(a)) * -2, -6 - 7 * sin(a))], pies, 5), abs(sin(a)) * 3, .015 * cos(2 * a), 5.5 * sin(a))
    if n < 24:  # se estira como un gato
        p = onda(n, 12, -.12)
        return pendulo(cuerpo(en_el_aire(e.mikan("paz" if n in (18, 19) else "nada", [(146 + p * 2, 0, -6 + p * 4)], ((p * 5, 9), (p * 5, 9)))), estira=.13), n, 5)
    if n < 36:  # la mandarina lo sigue de cerca
        p = onda(n, 6)
        return cuerpo(en_el_aire(e.mikan("nada", [(146 + p * 4, -24 - 6 * onda(n, 12), n * 30)], ((-9, -4 + 4 * p), (9, -4 - 4 * p)))), estira=.04 + .02 * p)
    k = n - 36  # rebota como un flan, y la mandarina llega después
    flan = -.36 * cos(k * 1.15) * 2.718 ** (-k / 4.2)
    fruta = clave(k, (0, -74), (6, 0))
    apoyo = clave(k, (5, 0), (6, -.06), (9, 0)) if k >= 5 else 0
    m = e.mikan("paz" if k in (11, 12) else "nada", [(146, fruta, clave(k, (0, -220), (6, -6)))])
    return polvo(k) + cuerpo(m, estira=flan + apoyo)


# ---------- Fuyu: la frazada hace de todo ----------

def fuyu(n):
    a = 2 * pi * n / 12
    if n < 12:  # pasitos cortos
        pies = ((-7 * sin(a), -max(0, -cos(a)) * 7), (7 * sin(a), -max(0, cos(a)) * 7))
        return cuerpo(e.fuyu("frio", 2 + 2 * sin(a), pies=pies, mira=4), abs(cos(a)) * 3, .015 * cos(2 * a), 2 + 1.5 * sin(a))
    if n < 24:
        p = onda(n, 12, -.12)
        s = en_el_aire(e.fuyu("frio", p * 3, pies=((p * 7, 10), (p * 7, 10))))
        lagrimas = "".join(gota(148 + lado * 78, 176 + (n + j * 6) % 12 * 5, clave((n + j * 6) % 12, (0, 0), (3, .8), (9, .7), (11, 0))) for j, lado in enumerate((-1, 1)))
        return pendulo(cuerpo(s, estira=.07) + lagrimas, n, 5)
    if n < 36:  # la frazada se infla como un paracaídas
        p = onda(n, 6)
        capa = (f("M148,190 C112,186 44,196 0,158 C-30,130 -40,78 -26,34 C-8,56 14,48 30,18 C46,44 68,40 84,2 C102,24 132,20 148,-12 C164,20 194,24 212,2 C228,40 250,44 266,18 C282,48 304,56 322,34 C336,78 326,130 296,158 C252,196 184,186 148,190Z", "#9d93e0")
                + l("M112,180 C70,160 40,110 30,40 M184,180 C226,160 256,110 266,40", "#8478cc", 3.6)
                + "".join(mover(f("M0,-7 L2,-2 L7,0 L2,2 L0,7 L-2,2 L-7,0 L-2,-2Z", "#ffe9a8", "none", 0), f"translate({x} {y})") for x, y in ((-4, 96), (22, 140), (300, 96), (274, 140), (4, 66), (292, 66))))
        pulover = f("M118,184 C106,204 101,226 103,244 Q148,257 193,244 C195,226 190,204 178,184Z", e.N1) + l("M105,238 Q148,251 191,238", e.N3, 5)
        manos = o(98, 238, 10, 9, "#fff1e6", L, 4.2) + o(195, 232, 10, 9, "#fff1e6", L, 4.2)
        s = (mover(capa, f"translate(148 190) scale({1 + .03 * p:.3f} {1 - .05 * p:.3f}) translate(-148 -190)") + colgando(lambda x: media(x, 272, 0), (131, 166), (16 + 8 * p, -16 + 8 * p), baja=0)
             + pulover + e.placa(146, 234, -4 + p * 3) + manos + e.fuyu_cabeza("frio") + e.bufanda())
        return cuerpo(s, estira=.03)
    k = n - 36  # la frazada le cae encima; después se asoma
    if k < 10:
        m = 3 * onda(k, 4) if k > 3 else 0
        bulto = (f(f"M34,274 C24,236 {58 + m:.0f},186 148,182 C{238 + m:.0f},186 272,236 262,274 C236,284 210,272 184,280 C160,286 136,272 110,280 C84,286 58,272 34,274Z", "#9d93e0")
                 + l("M86,214 q-14,18 -16,42 M210,214 q14,18 16,42 M148,206 q-4,24 2,48", "#8478cc", 3.6)
                 + "".join(mover(f("M0,-7 L2,-2 L7,0 L2,2 L0,7 L-2,2 L-7,0 L-2,-2Z", "#ffe9a8", "none", 0), f"translate({x} {y})") for x, y in ((104, 232), (182, 226), (62, 256), (232, 252), (126, 262))))
        return e.sombra() + polvo(k) + cuerpo(mover(e.rodetes(), f"translate({m:.1f} {152 + (6 if k % 4 > 1 else 0)})") + bulto, estira=golpe(k) * .9)
    sale = clave(k, (10, 0), (13, 1))
    return cuerpo(e.fuyu("feliz" if k < 12 else "frio", 0), clave(k, (10, 0), (12, 10), (14, 0)), clave(k, (10, -.3), (12, .08), (14, -.05), (16, 0)) * (1 if sale < 1 or k < 16 else 0))


TODOS = {"komugi": komugi, "nemu": nemu, "raika": raika, "mikan": mikan, "fuyu": fuyu}
