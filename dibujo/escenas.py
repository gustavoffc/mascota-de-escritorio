"""Las escenas. Cada una es una función: número de cuadro → dibujo."""

from math import exp, pi, sin

import elenco as e
from estilo import G, L, PIEL, dormida, f, l, medialuna, mover, o
from movimiento import (ABAJO, ARRIBA, brazo, brazos_raika, clave, corazon, cuerpo, dice, festeja, globo, gota, komugi,
                        nube, onda, pila, raika, zeta)

# ---------- escenas ----------

def mordida(x, y, giro, veces):
    """La medialuna, con cada mordisco un poco más chica."""
    if veces >= 3:
        return ""
    huecos = [(2, -27, 14), (-17, -21, 15)][:veces]
    def tapa(id_, resta):
        agujeros = "".join(o(a, b, r - resta, r - resta, "#000") for a, b, r in huecos)
        return f'<mask id="{id_}{veces}" maskUnits="userSpaceOnUse" x="-60" y="-60" width="120" height="120"><path d="M-60,-60 H60 V60 H-60Z" fill="#fff"/>{agujeros}</mask>'
    bordes = "".join(o(a, b, r, r, "none", L, 4) + o(a, b, r + 3.6, r + 3.6, "none", "#ffe9bd", 3.4) for a, b, r in huecos)
    forma = "M-28,8 C-30,-12 -12,-22 0,-22 C14,-22 30,-12 28,8 C24,12 18,11 15,6 C12,-1 6,-4 0,-4 C-6,-4 -12,-1 -15,6 C-18,11 -24,12 -28,8Z"
    return mover(tapa("m", 0) + tapa("b", 2) + f'<clipPath id="c"><path d="{forma}"/></clipPath>'
                 f'<g mask="url(#m{veces})">{medialuna(0, 0, 0)}</g><g mask="url(#b{veces})"><g clip-path="url(#c)">{bordes}</g></g>', f"translate({x:.1f} {y:.1f}) rotate({giro}) scale(1.12)")


def merienda(n):
    """Komugi: tres mordiscos y un saltito de felicidad."""
    mordiscos = sum(n >= c for c in (7, 17, 27))
    cerca = max(clave(n, (2, 0), (6, 1), (8, 1), (11, 0)), clave(n, (12, 0), (16, 1), (18, 1), (21, 0)), clave(n, (22, 0), (26, 1), (28, 1), (31, 0)))
    cerca = min(cerca, 1) if n < 28 else clave(n, (28, 1), (32, 0))
    y = 216 - cerca * 30
    if n < 36:
        abre = any(c - 2 <= n < c for c in (7, 17, 27))
        mastica = any(c <= n < c + 5 for c in (7, 17, 27)) or 27 <= n
        ojos = "felices" if mastica else "abiertos"
        boca = "zzz" if abre else ("masticando" if mastica and n % 4 < 2 else "zzz" if mastica else "gatito")
        migas = "".join(o(130 + 38 * (k % 2) + (n - c) * (k * 4 - 5), 182 + (n - c) ** 2 * 1.8 + k * 3, 2.6, 2.4, "#c97a2b") for c in (7, 17, 27) if c <= n < c + 5 for k in range(4))
        manos = ((112, 226 - cerca * 12), (124, y + 6)), ((184, 226 - cerca * 12), (173, y + 6))
        return e.sombra(100) + cuerpo(komugi(ojos, boca, *manos, giro=onda(n, 10) * 1.4, adelante=mordida(148.5, y, -4, mordiscos) + migas), estira=-.03 * cerca + .012 * onda(n, 12))
    salto = clave(n, (38, 0), (42, 34), (46, 0))
    estira = clave(n, (35, 0), (38, -.12), (40, .08), (44, .04), (46, -.1), (49, 0))
    alto = clave(n, (36, 0), (41, 1), (47, 1), (51, 0))
    manos = ((98 - 6 * alto, 214 - 22 * alto), (90 - 14 * alto, 236 - 66 * alto)), ((200 + 6 * alto, 214 - 22 * alto), (208 + 14 * alto, 236 - 66 * alto))
    brillos = corazon(30, 70 - (n - 38) * 2, clave(n, (38, 0), (41, 1.3), (48, 1.2), (51, 0))) + corazon(276, 92 - (n - 40) * 2, clave(n, (40, 0), (43, 1), (48, 1), (51, 0)))
    return e.sombra(100 - salto) + cuerpo(komugi("felices", "grito" if n < 47 else "gatito", *manos), salto, estira) + brillos


def cabezazo(n):
    """Nemu: se duerme arriba del mate, le explota el globo y se asusta."""
    if n < 14:
        return cuerpo(e.nemu("sueño", clave(n, (0, 4), (7, 6), (9, 3), (14, 9))), estira=.01 * onda(n, 14))
    if n < 42:
        respira = .5 - .5 * onda(n - 14, 14, .25)
        burbuja = clave(n, (17, 0), (24, 1.1), (30, .6), (41, 2.5))
        return cuerpo(e.nemu("dormido", 9 + respira * 3, burbuja), estira=-.02 + respira * .03)
    if n < 45:
        chispas = "".join(l(f"M{186 + sin(a) * 18:.0f},{150 - sin(a + pi / 2) * 18:.0f} L{186 + sin(a) * 30:.0f},{150 - sin(a + pi / 2) * 30:.0f}", "#6aa9cf", 4.4) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.25))
        return cuerpo(e.nemu("dormido", 6, 0), sube=0) + chispas
    if n < 54:
        salto = clave(n, (45, 0), (47, 26), (50, 0))
        lineas = l("M34,40 L20,26 M60,14 L54,-4 M262,40 L276,26 M236,14 L242,-4", "#ffb52e", 5) if n < 51 else ""
        return cuerpo(e.nemu("sobresalto", 0, 0, 4 if n < 50 else 0), salto, clave(n, (45, .07), (50, -.08), (53, 0))) + lineas
    return cuerpo(e.nemu("sueño", clave(n, (54, 0), (60, 4))), estira=.01 * onda(n, 14))


def pantalla(x, y, g):
    return mover(l("M0,0 L0,-24", L, 9) + l("M0,0 L0,-24", "#d3953a", 4) + o(0, -44, 25, 24, "#fff6e4", L, G) + f("M-22,-38 A25,24 0 0 0 22,-38 Q10,-46 0,-38 Q-10,-30 -22,-38Z", "#ff8f94", "none", 0)
                 + o(5, -53, 6, 6, "#ffcf5c") + l("M0,-24 L0,-32 M0,-24 L-9,-31 M0,-24 L9,-31", L, 2.6), f"translate({x:.1f} {y:.1f}) rotate({g:.1f})")


def que_calor(n):
    """Komugi se derrite y suspira; Fuyu, en cambio, por fin está contenta."""
    abanica = onda(n, 6)
    suspira = clave(n, (26, 0), (31, 1), (38, 1), (44, 0))
    mano = (250 + abanica * 4, 200)
    sudor = "".join(gota(x, y + ((n + d) % 24) * 1.7, clave((n + d) % 24, (0, 0), (4, 1), (18, 1), (23, 0))) for x, y, d in ((62, 128, 0), (236, 118, 9), (122, 62, 16)))
    suspiro = nube(96 - (n - 30) * 3.2, 196 - (n - 30) * .8, clave(n, (29, 0), (34, 1), (40, 1.2), (45, 0)))
    k = komugi("cerrados" if 27 < n < 42 else "cansados", "uff", ((100, 222), (92, 246)), ((214, 226), mano), giro=-3 + abanica * .8 - suspira * 3,
               ceja=-4, adelante=pantalla(mano[0], mano[1] + 4, -6 + abanica * 22))
    izquierda = e.sombra(100) + cuerpo(k, estira=-.03 - .05 * suspira + .012 * onda(n, 24)) + sudor + suspiro
    baila = onda(n, 24)
    corazones = "".join(corazon(x + 5 * onda(n + d, 12), y - ((n + d) % 24) * 2.2, clave((n + d) % 24, (0, 0), (5, 1.2), (17, 1.1), (23, 0))) for x, y, d in ((20, 90, 4), (282, 74, 14)))
    derecha = cuerpo(e.fuyu("feliz", baila * 4), sube=abs(onda(n, 24)) * 5, giro=baila * 2.5) + corazones
    texto = globo("¡qué calor!", 104, -26, 176, 1, clave(n, (3, 0), (6, 1.08), (8, 1), (22, 1), (25, 0))) + mover(globo("¡calentito!", 170, -30, 184, -1, clave(n, (30, 0), (33, 1.08), (35, 1), (50, 1), (53, 0))), "translate(350 0)")
    return izquierda + mover(derecha, "translate(350 0)") + texto


def torre_de_mandarinas(n):
    """Komugi le apila mandarinas en la cabeza a Mikan. A Mikan no le importa."""
    tiros = (7, 23)
    vuelo = 9
    aire, izq, der = "", ((100, 222), (92, 244)), ((198, 226), (204, 246))
    for c in tiros:
        if c - 7 <= n < c + 6:
            t = clave(n, (c - 7, 0), (c - 3, -1), (c, 1), (c + 5, 0))
            der = ((210 + t * 6, 208 - abs(t) * 12), (216 + t * 32, 214 - abs(t) * 46 - t * 14)) if t > 0 else ((206, 220 + t * 4), (210 + t * 20, 238 + t * 22))
            if n < c:
                aire = e.mandarina(der[1][0] + 2, der[1][1] - 14, 17, t * 30)
    lleno = sum(n >= c + vuelo for c in tiros)
    cae = max(0, n - 50)
    tambalea = clave(n, (33, 0), (38, 1), (50, 2.4)) * onda(n, 9) if n >= 33 else 0
    torre = [(146, 0, -6 + tambalea)]
    if n < 50:
        torre += [(146 + tambalea * 3 * k, -30 * k + (0 if n - tiros[k - 1] - vuelo > 1 else 3), 8 * (-1) ** k + tambalea * 3) for k in range(1, lleno + 1)]
    else:
        for k, lado in ((1, 1), (2, -1)):
            y = min(-30 * k - 18 * cae * k ** .5 + 3.6 * cae ** 2, 258)
            rueda = min(cae, 28) if lado < 0 else cae
            aire += mover(e.mandarina(146 + lado * (rueda * 11.5 + 8), y, 17, lado * rueda * 26), "translate(400 0)") if cae < 21 or lado < 0 else ""
    for k, c in enumerate(tiros, 1):
        if c <= n < c + vuelo:
            t = (n - c + 1) / vuelo
            x0, y0, x1, y1 = 250, 140, 546, -30 * k
            aire += e.mandarina(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 150 * 4 * t * (1 - t) * .5, 17, t * 400)
    golpe = max((clave(n, (c + vuelo - 1, 0), (c + vuelo, -.05), (c + vuelo + 4, 0)) for c in tiros), key=abs)
    m = cuerpo(e.mikan("paz" if n % 26 in (20, 21) or 53 <= n < 56 else "nada", torre), estira=golpe + .008 * onda(n, 32))
    ríe = 52 <= n < 76
    if ríe:
        izq, der = ((112, 224), (132, 206)), ((186, 224), (166, 206))
    salta = abs(onda(n, 10)) * 7 if ríe else 0
    k = komugi("susto" if ríe else "abiertos", "grito" if ríe or any(c <= n < c + vuelo for c in tiros) else "gatito", izq, der, giro=2 + (onda(n, 10) * 2 if ríe else 0))
    puntos = globo("• • •", 206, -34, 92, -1, clave(n, (57, 0), (60, 1.1), (62, 1), (75, 1), (78, 0)))
    return e.sombra(100) + cuerpo(k, salta) + mover(m + puntos, "translate(400 0)") + aire


def jugando(n, cx=148.0, cy=228.0, giro=0.0):
    """Los brazos de Raika con el joystick adelante, apretando botones."""
    aprieta = n % 2 * 2
    izq, der = brazos_raika(((92, 232), (cx - 27, cy + 3 - aprieta)), ((206, 232), (cx + 27, cy + 1 + aprieta)))
    return e.joystick(cx, cy, giro) + izq + der


def enojada(t):
    """Puños arriba, con el joystick en uno; t es el temblor."""
    izq, der = brazos_raika(((84, 214), (62, 186 + t * 2)), ((212, 214), (234, 184 - t * 2)))
    return izq + e.joystick(238 + t, 168, 24 + t * 2) + der


def bronca(n, desde, hasta):
    """El humo que le sale por las orejas."""
    t = (n - desde) % 10
    return "".join(mover(nube(118 + t * 5, 64 - t * 3, .85), f"translate(148 0) scale({lado} 1)") for lado in (-1, 1)) if desde <= n < hasta and t < 7 else ""


def fue_el_lag(n):
    """Raika: concentrada, pierde y le echa la culpa a internet."""
    furia = 34 <= n < 59
    tiembla = (n % 2 * 2 - 1) * 3.4 if furia and n < 58 else 0
    inclina = clave(n, (0, 0), (5, 7), (9, 7), (13, -8), (18, -8), (22, 5), (26, 0))
    levanta = 35 <= n < 58
    gesto = "furia" if furia else "perdió" if 26 <= n < 34 else "concentrada"
    s = raika(gesto, enojada(tiembla) if levanta else jugando(n if n < 26 or n > 60 else 0, 148 + inclina * 1.2, giro=inclina * 2.4),
              inclina, onda(n, 12) * (9 if furia else 3) - inclina * .5, mirada=inclina * .5, tiembla=tiembla)
    salto = abs(onda(n, 8)) * 9 if furia and n < 58 else 0
    texto = globo("perdí", 196, -30, 110, -1, clave(n, (26, 0), (28, 1.1), (30, 1), (33, 0))) + globo("¡fue el lag!", 176, -36, 196, -1, dice(n, 37, 60))
    return e.sombra(100) + cuerpo(s, salto, giro=inclina * .3, estira=clave(n, (26, 0), (29, -.06), (33, -.04), (36, 0))) + bronca(n, 36, 58) + texto


# ---------- según cómo está la compu ----------

def sin_memoria(n):
    """Komugi come de más y se infla; cuando se libera lugar, se desinfla."""
    k = clave(n, (0, .1), (7, .1), (10, .42), (17, .42), (20, .72), (27, .72), (31, 1), (58, 1), (66, .1))
    golpe = max((clave(n, (c, 0), (c + 1, -.07), (c + 4, .03), (c + 6, 0)) for c in (7, 17, 27, 58)), key=abs)
    trago = next((c for c in (7, 17, 27) if c - 7 <= n < c), None)
    sudor = ""
    if trago is not None:  # se la lleva entera a la boca
        cerca = clave(n, (trago - 6, 0), (trago - 1, 1))
        y = 218 - cerca * 32
        manos = ((112 - 34 * k, 224 - cerca * 10), (124, y + 6)), ((184 + 34 * k, 224 - cerca * 10), (173, y + 6))
        dibujo = komugi("abiertos", "grito" if n >= trago - 3 else "gatito", *manos, adelante=mordida(148.5, y, -4, 0), panza=k)
    elif n < 32:
        manos = ((106 - 40 * k, 220), (122 - 14 * k, 228)), ((190 + 40 * k, 220), (174 + 14 * k, 228))
        dibujo = komugi("felices", "masticando" if n % 4 < 2 else "zzz", *manos, panza=k)
    elif n < 58:
        manos = ((106 - 40 * k, 216), (122 - 12 * k, 234)), ((190 + 40 * k, 216), (174 + 12 * k, 234))
        dibujo = komugi("cansados", "uff", *manos, giro=onda(n, 13) * 3, ceja=-4, panza=k)
        sudor = "".join(gota(x, y + (n + d) % 13 * 2.4, clave((n + d) % 13, (0, 0), (3, 1), (9, 1), (12, 0))) for x, y, d in ((60, 124, 0), (238, 116, 6)))
    else:
        manos = ((104 - 40 * k, 218), (100 - 20 * k, 240)), ((194 + 40 * k, 218), (198 + 20 * k, 240))
        dibujo = komugi("cerrados" if n < 67 else "abiertos", "zzz" if n < 67 else "gatito", *manos, panza=k)
    pesada = clave(n, (32, 0), (36, 1), (54, 1), (58, 0)) * onda(n, 13)
    aire = "".join(nube(148 + lado * (40 + (n - 58) * 9), 182 - (n - 58) * 1.5, clave(n, (58, 0), (61, 1.1), (65, 1), (69, 0))) for lado in (-1, 1)) if n >= 58 else ""
    return e.sombra(100 + 16 * k) + cuerpo(dibujo, estira=golpe, giro=pesada * 4, x=pesada * 5) + sudor + aire + globo("no entra nada más…", 142, -36, 282, 1, dice(n, 35, 57))


def poca_bateria(n):
    """Raika se queda sin pila hasta que la enchufan. Nemu está siempre así."""
    nivel = clave(n, (0, .2), (14, .05), (57, .05), (67, 1), (73, 1), (83, .22))
    baja = clave(n, (0, .35), (14, 1), (56, 1), (60, 0), (73, 0), (83, .32))
    gesto = "bostezo" if 20 <= n < 32 else "canchera" if baja < .3 else "agotada"
    alto = clave(n, (57, 0), (61, 1), (68, 1), (73, 0))
    salto = clave(n, (57, 0), (61, 28), (65, 0))
    lento = onda(n, 28) * baja
    brazos = "".join(brazos_raika(*festeja("raika", alto)))
    enchufe = clave(n, (48, -90), (55, 84), (72, 84), (78, -90))
    cable = ""
    if 48 < n < 78:
        y = 238 - salto
        cable = (l(f"M-70,268 C-20,284 {enchufe - 60:.0f},{y + 26:.0f} {enchufe - 20:.0f},{y:.0f}", L, 9) + l(f"M-70,268 C-20,284 {enchufe - 60:.0f},{y + 26:.0f} {enchufe - 20:.0f},{y:.0f}", "#79c267", 4)
                 + mover(f("M-22,-9 L-2,-10 L-2,10 L-22,9Z", "#79c267") + l("M0,-5 H9 M0,5 H9", L, 4), f"translate({enchufe:.0f} {y:.0f})"))
    chispas = l("M30,30 L16,14 M62,6 L56,-10 M266,30 L280,14 M234,6 L240,-10", "#ffcf5c", 5) if 57 <= n < 63 else ""
    s = raika(gesto, brazos, giro=baja * 7 + lento * 2, cola=lento * 3, abre=-6 * baja + alto * 10)
    globito = globo(f"{round(nivel * 20) * 5} %", 168, -40, 200, -1, 1, "").replace('x="0" y="8"', 'x="42" y="9"')
    globito += mover(pila(nivel, nivel > .25 or n % 6 < 4), "translate(114 -41)")
    q = cuerpo(e.nemu("sueño", 4 + onda(n, 28) * 2), estira=.012 * onda(n, 28))
    return (e.sombra(100) + cable + cuerpo(s, salto, estira=-.05 * baja + .015 * lento, giro=baja * 1.5) + chispas + globito
            + mover(q + globo("yo siempre estoy así", 140, -40, 292, 1, dice(n, 32, 55)), "translate(350 0)"))


def sin_nadie(n):
    """No hay nadie: los cinco duermen bajo la misma frazada. Mikan tarda en darse cuenta."""
    def r(fase):
        return onda(n, 28, fase)
    k = cuerpo(dormida(zetas=False), estira=.018 * r(0), giro=4)
    q = cuerpo(e.nemu("dormido", 9 + r(.2) * 2, .9 + .6 * r(.2), termo_x=46), estira=.018 * r(.2), giro=3)
    fu = cuerpo(e.fuyu("dormida", -6 + r(.5) * 1.5, con_placa=False), estira=.018 * r(.5), giro=-3)
    ra = cuerpo(raika("dormida", "", giro=-9 + r(.7) * 1.5, cola=r(.7) * 1.5, sentada=True), estira=.018 * r(.7), giro=-3)
    cierra = 30 <= n < 32 or 54 <= n < 82
    m = cuerpo(e.mikan("paz" if cierra else "nada", [(146, r(.4), -6)]), estira=.012 * r(.4))
    # La frazada se levanta sobre las rodillas de cada uno y respira con ellos
    medios = (148, 353, 556, 760, 963)
    def alto(x):
        return 250 - sum((24 + 2.5 * r(j / 5)) * exp(-((x - m) / 62) ** 2) for j, m in enumerate(medios))
    arriba = [(x, alto(x)) for x in range(0, 1121, 20)]
    abajo = " ".join(f"Q{x - 28},{295 - 5 * (j % 2)} {x - 56},286" for j, x in enumerate(range(1120, 0, -56)))
    borde = " ".join(f"L{x},{y:.1f}" for x, y in arriba)
    frazada = (f(f"M-8,264 {borde} Q1136,264 1120,286 {abajo} Q-16,280 -8,264Z", "#9d93e0")
               + l("M" + " ".join(f"L{x},{y + 11:.1f}" for x, y in arriba[1:-1])[1:], "#c3bbf3", 5)
               + "".join(l(f"M{m + d},{alto(m + d) + 24:.0f} q{d * .12:.0f},12 {d * .3:.0f},20", "#8478cc", 3.4) for m in medios for d in (-44, 44))
               + "".join(mover(f("M0,-7 L2,-2 L7,0 L2,2 L0,7 L-2,2 L-7,0 L-2,-2Z", "#ffe9a8", "none", 0), f"translate({m + x} {y}) scale({t})") for m in medios for x, y, t in ((-16, 254, 1.1), (20, 266, .8), (92, 270, .9))))
    return (e.sombra(100) + k + mover(ra, "translate(815 0)") + mover(q, "translate(205 0)") + mover(fu, "translate(612 0)") + mover(m, "translate(408 0)") + frazada
            + zeta(n, 196, 6) + zeta(n + 9, 850, -2) + zeta(n + 18, 1070, 24) + (zeta(n, 610, 0) if 56 <= n < 82 else "")
            + globo("gané…", 990, -40, 124, -1, dice(n, 24, 48)))


# ---------- entre ellos ----------

def camino(n, *puntos):
    """Un punto que se mueve: (cuadro, x, y)."""
    return clave(n, *((c, x) for c, x, _ in puntos)), clave(n, *((c, y) for c, _, y in puntos))


def un_mate(n):
    """Nemu convida un mate. A Komugi, que vive a medialunas, le parece amargo."""
    corre = 290
    mx, my = camino(n, (7, 144, 222), (14, 268, 214), (20, 268, 214), (27, corre + 134, 222), (31, corre + 134, 222), (35, corre + 129, 208), (43, corre + 129, 208), (47, corre + 134, 226), (56, corre + 134, 226), (63, 268, 214), (66, 268, 214), (74, 144, 222))
    suyo = n < 21 or n >= 63
    hx, hy = (mx + 20, my + 5) if suyo else camino(n, (21, 288, 219), (27, 170, 226), (57, 170, 226), (63, 288, 219))
    derecha = brazo((182, 206), (206, 236), (hx, hy), e.CAMPERA, e.CAMPERA2)
    q = cuerpo(e.nemu("sueño", clave(n, (4, 4), (12, 9), (24, 9), (30, 4), (56, 4), (62, 8), (72, 4)), derecha=derecha, termo_x=44), estira=.01 * onda(n, 28))
    toma = 31 <= n < 43
    amargo = 43 <= n < 57
    # El brazo izquierdo de Komugi va a buscar el mate y después lo devuelve
    ix, iy = camino(n, (13, 92, 240), (20, -4, 220), (27, 116, 226), (31, 116, 226), (35, 111, 212), (43, 111, 212), (47, 116, 230), (56, 116, 230), (63, -4, 220), (70, 92, 240))
    dx, dy = camino(n, (22, 206, 242), (28, 154, 228), (31, 154, 228), (35, 149, 214), (43, 149, 214), (47, 154, 232), (54, 154, 232), (60, 206, 242))
    ojos, boca = ("susto", "uff") if amargo else ("cerrados", "") if toma else ("felices", "grito") if 14 <= n < 27 else ("abiertos", "gatito")
    tiembla = (n % 2 * 2 - 1) * 2.4 if 44 <= n < 53 else 0
    k = komugi(ojos, boca, (((92 + ix) / 2 - 4, 222 + (iy - 220) * .2), (ix, iy)), ((200, 220), (dx, dy)), giro=clave(n, (14, 0), (20, -5), (27, 0), (43, 0), (45, 6), (56, 4), (60, -4), (68, 0)))
    ella = cuerpo(k, clave(n, (43, 0), (45, 10), (48, 0)), .015 * onda(n, 14), x=tiembla)
    vapor = "".join(l(f"M{mx + x:.0f},{my - 22:.0f} q-5,-6 0,-11 q5,-6 0,-11", "#fff", 3.4, 'opacity=".55"') for x in (-9,)) if n < 28 else ""
    return (mover(e.sombra(100), f"translate({corre} 0)") + mover(ella, f"translate({corre} 0)") + q + e.mate(mx, my, 3 if suyo else 0) + vapor
            + (o(mx + 19, my + 5, 9.5, 8.5, PIEL, L, 4.2) if suyo else "") + (o(corre + ix, iy, 9.5, 8.5, PIEL, L, 4.2) + (o(corre + dx, dy, 9.5, 8.5, PIEL, L, 4.2) if 27 <= n < 56 else "") if n > 18 and n < 64 else "")
            + globo("¿un mate?", 124, -36, 166, 1, dice(n, 2, 20)) + globo("¡amargo!", corre + 170, -38, 162, -1, dice(n, 43, 58)))


def parpadeo(n):
    """El que parpadea pierde: Raika contra Mikan."""
    duelo = clave(n, (18, 0), (46, 1)) if n < 47 else 0
    tiembla = (n % 2 * 2 - 1) * 3 * duelo
    furia = 51 <= n < 70
    if furia:
        gesto, brazos = "furia", "".join(brazos_raika(((84, 214), (62, 186 + n % 2 * 5)), ((212, 214), (234, 186 - n % 2 * 5))))
    else:
        gesto = "dormida" if 47 <= n < 51 else "aguanta" if 24 <= n < 47 else "canchera"
        brazos = "".join(brazos_raika(((86, 214), (108, 236)), ((212, 214), (190, 236)) if n < 47 else ABAJO[1]))
    salto = abs(onda(n, 8)) * 9 if furia else 0
    r = cuerpo(raika(gesto, brazos, giro=3 * duelo, cola=onda(n, 12) * (8 if furia else 2), mirada=5 if 16 <= n < 47 else 0, tiembla=tiembla), salto, estira=-.03 * duelo)
    rayo = ""
    if 17 <= n < 47:
        a = 5 * (-1) ** (n // 2)
        d = f"M262,140 L282,{132 + a} L292,{148 - a} L310,{130 + a} L322,{147 - a} L344,140"
        rayo = l(d, L, 9) + l(d, "#ffcf5c", 4.4)
    sudor = "".join(gota(x, y + (n + d) % 12 * 2.6, clave((n + d) % 12, (0, 0), (3, 1), (8, 1), (11, 0))) for x, y, d in ((40, 96, 0), (252, 60, 6))) if 28 <= n < 47 else ""
    plin = l("M66,112 l-12,-7 M62,126 h-14 M230,112 l12,-7 M234,126 h14", "#ffcf5c", 5) if 47 <= n < 51 else ""
    m = cuerpo(e.mikan("paz" if 58 <= n < 62 else "nada"), estira=.008 * onda(n, 26))
    return (e.sombra(100) + r + sudor + plin + bronca(n, 52, 70) + mover(m, "translate(350 0)") + rayo
            + globo("el que parpadea pierde", 126, -40, 330, 1, dice(n, 1, 18)) + globo("¡otra vez!", 180, -40, 172, -1, dice(n, 52, 72))
            + mover(corazon(272, 40 - (n - 60), clave(n, (60, 0), (63, 1.2), (70, 1.1), (74, 0))), "translate(350 0)"))


def una_partida(n):
    """Raika lo invita a jugar. Nemu dice que sí y se duerme en el acto."""
    invita = clave(n, (1, 0), (5, 1), (18, 1), (22, 0), (70, 0))
    furia = 52 <= n < 68
    tiembla = (n % 2 * 2 - 1) * 3.2 if furia else 0
    if furia:
        gesto, brazos = "furia", enojada(tiembla)
    elif n < 21 or n >= 68:
        gesto = "canchera"
        x, y = 175 + invita * 78, 228 - invita * 66
        izq, der = brazos_raika(ABAJO[0], ((206, 226 - invita * 18), (x - 6, y + 16)))
        brazos = izq + e.joystick(x, y, 14 * invita) + der
    else:
        gesto, brazos = "perdió" if n >= 44 else "concentrada", jugando(n if n < 44 else 0)
    mira = clave(n, (43, 0), (45, 6), (51, 6), (52, 0))
    r = cuerpo(raika(gesto, brazos, giro=clave(n, (22, 0), (27, 5), (33, -5), (40, 0)) + mira, cola=onda(n, 12) * (9 if furia else 3), mirada=mira, tiembla=tiembla), abs(onda(n, 8)) * 10 if furia else 0)
    if n < 33 or n >= 66:
        q = e.nemu("sueño", clave(n, (20, 4), (24, 9), (27, 4), (33, 9)) if n < 33 else 4)
    elif n < 54:
        q = e.nemu("dormido", 10 + onda(n, 14) * 2, clave(n, (35, 0), (42, 1.3), (47, .8), (53, 2.1)))
    else:
        q = e.nemu("sobresalto", 0, 0, 4 if n < 59 else 0)
    asusta = clave(n, (54, 0), (56, 28), (59, 0))
    lineas = l("M34,40 L20,26 M60,14 L54,-4 M262,40 L276,26 M236,14 L242,-4", "#ffcf5c", 5) if 54 <= n < 61 else ""
    otro = cuerpo(q, asusta, clave(n, (54, .06), (59, -.08), (62, 0)) if n >= 54 else .01 * onda(n, 14)) + lineas
    return (e.sombra(100) + r + bronca(n, 53, 67) + mover(otro + globo("bueno…", 140, -40, 136, 1, dice(n, 20, 34)), "translate(350 0)")
            + globo("¿una partida?", 150, -40, 214, 1, dice(n, 2, 19)) + globo("¡eh!", 200, -40, 92, -1, dice(n, 52, 67)))


def abrazo(n):
    """Fuyu tiene frío y Mikan es calentito."""
    corre = clave(n, (14, 0), (28, 112), (66, 112), (80, 0))
    va = 14 < n < 28 or 66 < n < 80
    junto = 28 <= n < 66
    m = cuerpo(e.mikan("paz" if 40 <= n < 42 or 52 <= n < 66 else "nada"), estira=clave(n, (27, 0), (29, -.05), (33, 0)), giro=clave(n, (27, 0), (30, 4), (63, 4), (67, 0)))
    mimo = onda(n, 19) * 2 if junto else 0
    fu = cuerpo(e.fuyu("frio" if n < 24 or n >= 78 else "feliz", clave(n, (24, 0), (30, 9), (62, 9), (68, 0)) + mimo, con_placa=False), abs(onda(n, 7)) * 6 if va else 0,
                giro=clave(n, (24, 0), (30, 4), (62, 4), (68, 0)), x=corre)
    brazo_ = ""
    if junto:
        brazo_ = brazo((corre + 206, 224), (corre + 246, 250), (corre + 292, 232 + mimo), "#9d93e0", "#c3bbf3", 13)
    corazones = "".join(corazon(x + 5 * onda(n + d, 12), 40 - (n + d) % 19 * 2.4, clave((n + d) % 19, (0, 0), (4, 1.2), (13, 1.1), (18, 0))) for x, d in ((300, 0), (338, 9))) if 32 <= n < 66 else ""
    return (e.sombra(100) + mover(e.sombra(100), "translate(290 0)") + mover(m, "translate(290 0)") + fu + brazo_ + corazones
            + globo("tengo frío…", 134, -40, 182, 1, dice(n, 1, 15)) + globo("qué calorcito", 180, -40, 206, 1, dice(n, 32, 60)))


def la_ola(n):
    """Todos saltan en orden. Nemu se durmió y Mikan salta a su manera."""
    def salto(desde, alto=42):
        return clave(n, (desde, 0), (desde + 3, alto), (desde + 6, 0)), clave(n, (desde - 3, 0), (desde, -.09), (desde + 2, .07), (desde + 5, .03), (desde + 7, -.08), (desde + 10, 0)), clave(n, (desde - 2, 0), (desde + 2, 1), (desde + 7, 1), (desde + 11, 0))
    fiesta = 58 <= n < 76
    def pose(desde, fase):
        sube, estira, alto = salto(desde)
        if fiesta:
            sube, alto = abs(onda(n, 12, fase)) * 26, 1
        elif 76 <= n:
            alto = clave(n, (76, 1), (82, 0))
        return sube, estira, alto
    sk, ek, ak = pose(4, 0)
    sr, er, ar = pose(10, .25)
    sf, ef, _ = pose(16, .1)
    k = cuerpo(komugi("felices" if ak > .4 else "abiertos", "grito" if ak > .4 else "gatito", *festeja("komugi", ak)), sk, ek)
    espera = 24 <= n < 38
    r = cuerpo(raika("furia" if 28 <= n < 38 else "canchera", "".join(brazos_raika(*festeja("raika", ar))), cola=onda(n, 12) * 3, abre=ar * 10, mirada=6 if espera else 0), sr, er)
    fu = cuerpo(e.fuyu("feliz", onda(n, 24) * 2), sf, ef)
    if 37 <= n < 54:
        q = cuerpo(e.nemu("sobresalto", 0, 0, 4 if n < 44 else 0), *salto(38, 46)[:2])
    elif 54 <= n < 64:
        q = cuerpo(e.nemu("sueño", 4 + clave(n, (54, 0), (63, 5))))
    else:
        q = cuerpo(e.nemu("dormido", 9 + onda(n, 28) * 2, .8 + .5 * onda(n, 28)), estira=.015 * onda(n, 28))
    vuela = clave(n, (48, 0), (52, 46), (56, 0))
    m = cuerpo(e.mikan("paz" if 58 <= n < 61 else "nada", [(146, -vuela, -6 + clave(n, (48, 0), (56, 360)))]))
    lugares = [(k, 0), (r, 268), (fu, 545), (q, 790), (m, 1045)]
    return ("".join(mover(e.sombra(100) + quien, f"translate({x} 0)") for quien, x in lugares) + globo("¡Nemu!", 268 + 200, -46, 134, -1, dice(n, 28, 42))
            + "".join(corazon(x, 30 - (n - 58) * 1.6, clave(n, (58, 0), (62, 1.3), (72, 1.2), (76, 0))) for x in (272, 560, 1040)))
