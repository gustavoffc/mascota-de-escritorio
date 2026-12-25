"""Los compañeros de Komugi, con el mismo estilo. Uso: python elenco.py → bocetos/{nemu,raika,mikan,fuyu}*.svg"""

from pathlib import Path

from estilo import CARA, DEF, L, LO, PIEL, PIEL2, G, f, l, mareados, mover, o


# ---------- partes que comparten ----------

def degrade(id_, y1, y2, *colores):
    paradas = "".join(f'<stop offset="{n / (len(colores) - 1):.2f}" stop-color="{c}"/>' for n, c in enumerate(colores))
    return f'<linearGradient id="{id_}" gradientUnits="userSpaceOnUse" x1="0" y1="{y1}" x2="0" y2="{y2}">{paradas}</linearGradient>'


def cara(sombra=True):
    return f(CARA, PIEL) + (f("M64,108 C96,136 204,136 232,106 L236,70 H60Z", PIEL2, "none", 0, 'opacity=".7" clip-path="url(#cara)"') if sombra else "")


def rubor(c="#ff9a98", r="#e8696f"):
    return "".join(o(x, 171, 15, 7.5, c, e='opacity=".55"')
                   + "".join(l(f"M{x-7+n*7},167 l-3,8", r, 2.6, 'opacity=".8"') for n in range(3)) for x in (80, 216))


def iris(x, y, id_, rx=21.5, ry=27, pupila=(10, 14), luz="#ffffff"):
    return (o(x, y, rx, ry, f"url(#{id_})", LO, 2.4) + o(x, y - 3, *pupila, "#2b1d3a")
            + f(f"M{x-rx*.8},{y+10} Q{x},{y+ry*1.25} {x+rx*.8},{y+10} Q{x},{y+20} {x-rx*.8},{y+10}Z", luz, "none", 0, 'opacity=".6"')
            + o(x - 8, y - 12, 7.5, 9, "#fff") + o(x + 10, y + 9, 4, 4.6, "#fff"))


def cerrados(y=144):
    return "".join(l(f"M{x-20},{y} Q{x},{y+16} {x+20},{y}", LO, 5.6) for x in (101, 195))


def felices(y=146):
    return "".join(l(f"M{x-20},{y} Q{x},{y-26} {x+20},{y}", LO, 6.2) for x in (101, 195))


def apretados(y=140):
    return l(f"M82,{y-15} L117,{y+1} L82,{y+16}", LO, 6.4) + l(f"M214,{y-15} L179,{y+1} L214,{y+16}", LO, 6.4)


def sombra(rx=112):
    return o(148, 274, rx, 11, "#5a4a78", e='opacity=".16"')


def manga(d, color, mano, puño="", tono=""):
    """Brazo abierto en el hombro, para que se una con el cuerpo."""
    return o(*mano, 9.5, 8.5, PIEL, L, 4.2) + f(d, color, "none", 0) + l(d, L, G) + (l(puño, tono, 5) if puño else "")


# ---------- Nemu: vive a mate y siempre tiene sueño ----------

T1, T2, T3 = "#7fa77a", "#5b8468", "#456b5a"
CAMPERA, CAMPERA2 = "#f2bd58", "#d3953a"


def nemu_cabeza(gesto, burbuja=1.0, mira=0):
    atras = ("M148,26 C132,24 121,16 116,4 C106,14 102,24 103,33 C87,31 73,35 61,45 C65,49 67,52 68,56 C48,70 38,90 36,112 C30,113 24,111 17,107 "
             "C18,123 24,134 34,142 C32,152 26,160 18,166 C32,172 46,170 56,164 C56,174 58,182 62,190 C70,184 76,177 79,168 L217,168 C221,178 228,185 237,190 "
             "C240,182 241,173 241,164 C252,170 266,172 280,166 C270,160 264,152 262,142 C272,134 278,122 279,107 C272,112 266,113 260,112 "
             "C258,88 246,67 227,55 C231,49 237,45 245,43 C232,34 216,31 201,34 C202,23 198,11 188,2 C183,15 172,25 148,26Z")
    flequillo = ("M46,140 C32,76 82,30 148,30 C216,30 264,76 250,140 C247,127 241,118 233,111 C232,120 226,127 216,131 C217,120 215,111 209,102 "
                 "C202,115 191,123 175,127 C180,115 180,104 175,95 C165,112 149,122 127,126 C134,116 135,107 131,98 C121,111 106,119 89,122 C92,114 91,108 87,101 C73,111 56,122 46,140Z")
    if gesto == "sueño":
        ojos = ""
        for x, s in ((101, 1), (195, -1)):
            ojos += (iris(x + mira, 140, "nemu-iris") + f(f"M{x-27},{104} H{x+27} V{136} Q{x},{127} {x-27},{136}Z", PIEL, "none", 0)
                     + l(f"M{x-25*s},{138} Q{x},{125} {x+24*s},{133}", LO, 6.6) + l(f"M{x-17*s},{123} Q{x},{116} {x+15*s},{120}", L, 2.8)
                     + l(f"M{x-10},{172} Q{x},{176} {x+10},{172}", "#c98f86", 3))
        boca = l("M137,169 Q143,165 148,169 Q153,173 159,168", L, 3.6)
    else:
        ojos, boca = cerrados(), o(150, 171, 6, 5, "#c9445a", L, 3)
        if burbuja > 0:
            boca += mover(o(12, -5, 11, 12, "#cfeaf8", "#6aa9cf", 3 / max(burbuja, .3), 'opacity=".9"') + o(8, -10, 3, 3.4, "#fff"), f"translate(154 169) scale({burbuja:.2f})")
    if gesto == "sobresalto":
        ojos = "".join(o(x, 140, 22, 26, "#fff", LO, 5) + o(x, 140, 8, 9.5, "#6f8f33") + o(x, 140, 4, 5, LO) + o(x - 3, 136, 2.6, 3, "#fff") for x in (101, 195))
        boca = o(148, 172, 7, 8, "#c9445a", L, 3.4)
    brote = (l("M148,34 C147,22 149,14 151,6", L, 10) + f("M151,8 C136,8 126,-2 124,-16 C140,-17 151,-8 151,8Z", "#a9cf6b") + f("M151,8 C153,-8 164,-18 181,-16 C179,0 168,9 151,8Z", "#8fbd57")
             + l("M148,33 C147,22 149,14 151,8", "#8fbd57", 4) + l("M133,-9 Q143,-5 149,4 M172,-9 Q161,-5 154,4", "#6f9a41", 2.4))
    # Los párpados van debajo del flequillo; el resto del pelo, encima
    return (f(atras, "url(#nemu-atras)") + cara(False) + ojos + rubor() + boca + brote + f(flequillo, T1)
            + f("M50,130 C44,98 60,64 88,47 C76,72 76,88 87,101 C73,111 58,120 50,130Z", T2, "none", 0, 'opacity=".5"')
            + f("M246,130 C254,96 238,64 210,47 C226,74 232,94 233,111 C240,117 244,123 246,130Z", T2, "none", 0, 'opacity=".5"')
            + l("M131,98 C129,82 132,70 139,58", T2, 3.6) + l("M175,95 C174,80 168,66 160,54", T2, 3.6) + l("M209,102 C207,88 202,76 195,66", T2, 3.6)
            + l("M80,80 Q88,64 101,55", "#e4f3d3", 8) + l("M111,50 l5,-2", "#e4f3d3", 7))


def mate(x, y, g=0):
    return mover(l("M5,-10 L10,-30 L20,-36", L, 8) + l("M5,-10 L10,-30 L20,-36", "#d9dfe8", 3.4) + o(19, -36, 4, 3, "#e8c15a", L, 2.4)
                 + f("M-17,-9 C-24,10 -15,25 0,25 C15,25 24,10 17,-9Z", "#a8623c") + f("M-14,4 C-15,14 -10,20 -4,21", "none", "#d08a5c", 4)
                 + o(0, -10, 18, 7, "#d9dfe8", L, 4) + o(0, -10.500, 12, 3.8, "#8fbd57"), f"translate({x} {y}) rotate({g})")


def termo(x, y, g):
    return mover(f("M-15,-34 L-15,30 Q0,37 15,30 L15,-34Z", "#5fa8a0") + f("M-15,-4 H15 V8 H-15Z", "#f6efe0", L, 3) + f("M-12,-54 Q0,-60 12,-54 L15,-34 Q0,-29 -15,-34Z", "#dfe4ea")
                 + l("M-8,-26 V-12 M-8,16 V24", "#a5dad2", 3.6), f"translate({x:.1f} {y:.1f}) rotate({g:.1f})")


def nemu(gesto="sueño", giro=4.0, burbuja=1.0, sube=0.0, derecha=None, termo_x=250):
    """`derecha`: otro dibujo para el mate y el brazo derecho, cuando no lo tiene en la falda."""
    piernas = (f("M72,262 C64,244 90,234 116,242 C138,250 160,250 182,242 C206,234 232,244 224,262 C216,278 188,276 148,268 C108,276 80,278 72,262Z", "#6d6a94")
               + l("M116,262 Q134,252 148,266 M180,262 Q164,252 148,266", "#524f78", 3.6)
               + o(98, 272, 17, 10, "#fff", L, G) + o(198, 272, 17, 10, "#fff", L, G) + l("M106,264 q4,8 0,16 M190,264 q-4,8 0,16", "#8fbd57", 3.4))
    cuerpo = (f("M112,182 C98,202 90,226 92,248 Q148,262 206,248 C208,226 198,202 186,182Z", CAMPERA) + l("M94,243 Q148,256 204,243", CAMPERA2, 5))
    capucha = f("M98,184 C104,206 130,212 148,204 C166,212 192,206 198,184 C180,192 116,192 98,184Z", CAMPERA2)
    return (sombra() + (termo(termo_x, 238, 6 if termo_x > 148 else -6) if termo_x else "") + cuerpo + piernas + mover(nemu_cabeza(gesto, burbuja), f"translate(0 {-sube:.1f}) rotate({giro:.1f} 148 186)") + capucha
            + (mate(144, 222 - sube * .6, 3) + o(168, 224, 9.5, 8.5, PIEL, L, 4.2) if derecha is None else "") + o(121, 224, 9.5, 8.5, PIEL, L, 4.2)
            + f("M100,206 C86,218 84,236 94,243 C108,244 121,233 125,219 C120,206 110,201 100,206Z", CAMPERA) + l("M122,221 Q115,212 105,212", CAMPERA2, 4.6)
            + (f("M197,206 C211,218 213,236 203,243 C189,244 176,233 172,219 C177,206 187,201 197,206Z", CAMPERA) + l("M175,221 Q182,212 192,212", CAMPERA2, 4.6) if derecha is None else derecha))


# ---------- Raika: competitiva, no sabe perder ----------

Z1, Z2 = "#4b4169", "#372e52"
ROSA, CIAN = "#ff6fae", "#5fe0e6"


def raika_cabeza(gesto, mirada=0):
    flequillo = ("M49,142 C33,78 84,30 148,30 C214,30 263,78 247,142 C241,133 237,124 235,113 L215,118 L210,102 L203,120 L172,122 L166,105 L159,122 "
                 "L123,121 L117,103 L109,120 L85,116 L80,101 L72,113 C66,120 57,130 49,142Z")
    lado = "M54,108 C45,134 45,160 49,190 L77,185 C75,158 77,134 73,112Z"
    if gesto != "furia":
        ojos = ""
        for x, s in ((101, 1), (195, -1)):
            ojos += (o(x, 139, 23, 26, "#fff") + iris(x + s + mirada, 140, "raika-iris", 21, 25, (5.5, 17))
                     + f(f"M{x-35*s},{116} C{x-28*s},{122} {x-24*s},{121} {x-20*s},{117} C{x-8*s},{107} {x+12*s},{113} {x+25*s},{131} C{x+10*s},{122} {x-6*s},{119} {x-17*s},{128} L{x-23*s},{140} L{x-25*s},{128} L{x-34*s},{128} L{x-28*s},{123}Z", LO, LO, 2.4))
        cejas = l("M84,93 Q98,92 113,103", "#2b2342", 5) + l("M212,93 Q198,92 183,103", "#2b2342", 5)
        boca = (f("M128,162 Q148,172 172,157 C172,176 162,185 149,185 C137,185 129,176 128,162Z", "#fff", L, 3.8)
                + l("M131,174 l7,-4 l6,5 l7,-5 l6,5 l7,-6 l5,2", L, 2.4))
        extra = ""
        if gesto == "concentrada":
            boca = l("M134,167 Q148,173 163,165", L, 3.8) + f("M150,169 C150,181 154,186 160,184 C166,181 165,173 162,167Z", "#ff9aa2", L, 3)
        elif gesto == "perdió":
            boca = l("M132,176 q5,-9 10,0 q5,9 11,0 q5,-9 11,0", L, 4)
        elif gesto == "aguanta":
            boca = l("M126,174 l7,-6 l7,6 l7,-6 l7,6 l7,-6 l7,6", L, 4)
            ojos += "".join(l(f"M{x-20},150 l6,-3 M{x-18},158 l7,-4 M{x+20},150 l-6,-3 M{x+18},158 l-7,-4", "#f0607a", 2.6) + o(x, 163, 15, 5, "#c9f1ff", "#5fb0dc", 2.2) for x in (101, 195))
        elif gesto == "mareada":
            ojos, cejas = mareados(mirada), l("M84,100 Q98,92 112,97 M212,100 Q198,92 184,97", "#2b2342", 4.6)
            boca = l("M132,176 q5,-9 10,0 q5,9 11,0 q5,-9 11,0", L, 4)
        elif gesto == "agotada":
            ojos = f'<g clip-path="url(#medio)">{ojos}</g>' + "".join(l(f"M{x-27*s},135 Q{x},126 {x+24*s},131", LO, 6.4) for x, s in ((101, 1), (195, -1)))
            cejas, boca = l("M84,104 Q98,97 112,99 M212,104 Q198,97 184,99", "#2b2342", 4.6), l("M136,172 Q148,165 160,172", L, 3.8)
        elif gesto in ("dormida", "bostezo"):
            ojos, cejas = cerrados(), l("M86,102 Q99,95 112,99 M210,102 Q197,95 184,99", "#2b2342", 4.6)
            boca = o(148, 171, 6, 5, "#c9445a", L, 3) if gesto == "dormida" else o(148, 173, 13, 15, "#c9445a", L, 4) + o(148, 181, 8, 5, "#ff9aa2") + o(222, 160, 5, 6.5, "#a9e2fa", "#5fb0dc", 2.4)
    else:
        ojos, cejas = apretados(), l("M82,104 L114,116", "#2b2342", 6) + l("M214,104 L182,116", "#2b2342", 6)
        boca = f("M124,166 Q148,154 172,166 C176,184 164,192 148,192 C132,192 120,184 124,166Z", "#c9445a", L, 4) + f("M128,166 l5,8 l6,-10Z M168,166 l-5,8 l-6,-10Z", "#fff", "none", 0) \
            + f("M133,186 C140,176 156,176 163,186 C156,190 140,190 133,186Z", "#ff9aa2", "none", 0)
        extra = l("M224,58 q8,3 10,-7 M240,50 q-3,8 7,10 M247,66 q-8,-3 -10,7 M231,74 q3,-8 -7,-10", "#ff3f5e", 5)
    oreja = f("M76,42 L74,2 Q96,8 112,26Z", Z2) + f("M84,32 L83,14 Q93,18 100,25Z", CIAN, "none", 0)
    espejo = "translate(296 0) scale(-1 1)"
    copa = o(47, 128, 17, 24, Z2, L, G) + o(43, 128, 9, 15, CIAN, L, 3) + o(41, 122, 2.6, 4, "#fff")
    return (cara() + rubor() + boca + f(lado, "url(#raika-lado)") + mover(f(lado, "url(#raika-lado)"), espejo) + f(flequillo, Z1)
            + l("M117,103 C115,86 119,70 126,58 M166,105 C166,88 163,72 157,58 M210,102 C208,86 204,72 197,62", Z2, 3.6)
            + l("M80,78 Q88,63 101,54", "#b9a9e6", 8) + l("M111,49 l5,-2", "#b9a9e6", 7) + f("M172,122 L166,105 L159,122 L163,122 L166,113 L169,122Z", ROSA, ROSA, 2)
            + ojos + cejas + oreja + mover(oreja, espejo)
            + l("M50,116 C38,60 84,22 148,22 C212,22 258,60 246,116", L, 15) + l("M50,116 C38,60 84,22 148,22 C212,22 258,60 246,116", "#f5f1ff", 6.4)
            + copa + mover(copa, espejo) + l("M50,150 Q62,186 104,187", L, 8.500) + l("M50,150 Q62,186 104,187", "#f5f1ff", 2.8) + o(107, 187, 7, 5.5, CIAN, L, 3) + extra)


def coleta():
    return (f("M74,58 C36,46 6,76 4,122 C3,158 -6,184 -24,202 C-6,206 8,201 18,192 C18,212 12,226 2,238 C28,236 47,218 55,190 C63,160 62,126 78,98Z", "url(#raika-cola)")
            + l("M18,192 C26,178 28,162 28,146 M34,206 C42,186 44,166 44,150", "#c94785", 3.4) + f("M64,54 C72,50 82,56 84,66 C86,80 82,92 74,96 C62,90 56,66 64,54Z", CIAN))


def joystick(x, y, g):
    return mover(f("M-28,-8 C-26,-17 -13,-15 -9,-12 L9,-12 C13,-15 26,-17 28,-8 C33,7 32,18 25,19 C17,19 14,8 9,6 L-9,6 C-14,8 -17,19 -25,19 C-32,18 -33,7 -28,-8Z", "#f5f1ff", L, 4)
                 + l("M-21,-3 h10 M-16,-8 v10", Z2, 3.6) + o(13, -4, 3, 3, ROSA) + o(20, -7, 3, 3, CIAN) + o(20, 1, 3, 3, "#ffd257") + o(0, -4, 3, 3, "#c5b9e8"),
                 f"translate({x} {y}) rotate({g})")


def pierna_rayada(x, y, g):
    return mover(f("M-10,-36 L-9,-2 Q0,3 9,-2 L10,-36Z", Z1) + l("M-8,-22 Q0,-19 8,-22 M-8,-11 Q0,-8 8,-11", ROSA, 4)
                 + f("M-11,-6 C-16,2 -17,9 -13,11 L14,11 C17,8 15,0 10,-6 Q0,-2 -11,-6Z", "#f5f1ff") + l("M-12,8 H13", CIAN, 3.4), f"translate({x} {y}) rotate({g})")


def raika():
    cuerpo = (f("M118,180 C104,196 95,218 95,238 Q148,254 203,238 C202,218 194,196 180,180Z", Z1) + f("M134,186 L132,246 Q148,249 166,246 L164,186Z", "#f5f1ff", L, 3.6)
              + f("M151,206 l-11,17 h8 l-4,15 l14,-19 h-8 l5,-13Z", "#ffd257", L, 2.6) + l("M97,233 Q114,240 130,242 M168,242 Q186,240 201,233", ROSA, 5))
    return (mover(coleta(), "rotate(5 74 70)") + mover(mover(coleta(), "rotate(-7 74 70)"), "translate(296 0) scale(-1 1)")
            + pierna_rayada(122, 270, 12) + pierna_rayada(178, 270, -12) + cuerpo
            + manga("M120,190 C98,194 78,210 74,224 C80,237 98,243 114,236 C115,228 113,223 108,220 C113,214 119,211 126,208", Z1, (117, 230), "M106,221 Q112,228 111,235", ROSA)
            + mover(raika_cabeza("canchera"), "rotate(-4 148 186)")
            + joystick(268, 136, 18) + manga("M178,192 C200,194 216,186 224,172 C230,162 238,155 246,152 C260,155 268,166 267,176 C254,200 226,216 184,214", Z1, (259, 151), "M248,155 Q260,160 264,173", ROSA)
            + l("M288,100 l5,-10 M300,112 l10,-5 M272,96 l-1,-10", "#ffb52e", 4))


# ---------- Mikan: nada le importa, y está bien así ----------

C1, C2, C3 = "#c08a5c", "#93643f", "#e2b98a"
NARANJA = "#ff9f3e"


def mandarina(x, y, r, g=0):
    return mover(o(0, 0, r, r * .92, NARANJA, L, G) + f(f"M{-r*.75},{r*.35} Q0,{r*1.2} {r*.8},{r*.2} Q{r*.2},{r*.8} {-r*.75},{r*.35}Z", "#e8792b", "none", 0, 'opacity=".55"')
                 + l(f"M{-r*.55},{-r*.3} Q{-r*.4},{-r*.55} {-r*.15},{-r*.62}", "#ffdca0", max(3, r * .16))
                 + f(f"M1,{-r*.88} C{r*.15},{-r*1.5} {r*.7},{-r*1.75} {r*1.1},{-r*1.55} C{r*1.05},{-r*1.05} {r*.6},{-r*.8} 1,{-r*.88}Z", "#8fbd57", L, 3.6), f"translate({x} {y}) rotate({g})")


def mikan_cabeza(gesto, mira=0):
    capucha = "M148,12 C72,12 26,62 26,130 C26,180 68,206 148,206 C228,206 270,180 270,130 C270,62 224,12 148,12Z"
    pelo = ("M62,136 C52,82 96,60 148,60 C202,60 244,82 234,136 C230,122 222,113 213,107 C208,116 199,121 187,123 C191,112 189,104 184,97 "
            "C172,112 154,119 131,119 C140,110 142,101 139,93 C126,107 107,115 87,116 C90,110 89,106 86,102 C75,109 67,121 62,136Z")
    if gesto == "nada":
        ojos = "".join(o(x, 142, 11.5, 15, LO) + o(x - 3.5, 136, 4, 5, "#fff") + o(x + 3.5, 148, 2, 2.4, "#fff") for x in (104 + mira, 192 + mira))
        ojos += l("M94,118 h17 M185,118 h17", "#8a5836", 4)
    else:
        ojos = "".join(l(f"M{x-16},142 H{x+16}", LO, 5.6) for x in (104, 192))
    oreja = o(52, 30, 19, 17, C1, L, G) + o(53, 32, 9, 8, C2)
    hocico = (o(148, 40, 33, 17, C2, L, 4) + o(137, 35, 3.4, 4, LO) + o(159, 35, 3.4, 4, LO) + l("M148,41 v8", LO, 3)
              + "".join(l(f"M{x-8},38 h16", LO, 4.6) for x in (94, 202)))
    return (oreja + mover(oreja, "translate(296 0) scale(-1 1)") + f(capucha, C1) + f("M38,150 C44,186 84,200 148,200 C212,200 252,186 258,150 C262,184 224,204 148,204 C72,204 34,184 38,150Z", C2, "none", 0, 'opacity=".55"')
            + hocico + l("M50,74 Q58,58 70,48", C3, 7) + f(CARA, "none", L, 21) + f(CARA, "none", C3, 12) + cara() + rubor() + l("M138,163 Q143,169 148,164 Q153,169 158,163", L, 3.6)
            + ojos + f(pelo, "#a96b43") + l("M139,93 C137,82 140,74 145,67 M184,97 C183,86 178,76 172,69", "#83502f", 3.4) + l("M92,82 Q99,74 108,70", "#f3d0a6", 6.4))


def mikan(gesto="nada", torre=None, pies=((0, 0), (0, 0)), mira=0):
    """`torre`: las mandarinas de la cabeza, cada una (x, y, giro). `pies`: cuánto se corre cada uno."""
    cuerpo = (f("M110,190 C84,206 72,236 80,262 C98,278 198,278 216,262 C224,236 212,206 186,190Z", C1) + o(148, 240, 42, 32, C3, e='opacity=".85"'))
    pie = o(106, 270, 21, 12, C2, L, G) + l("M97,265 v8 M106,264 v9 M115,265 v8", LO, 2.6)
    brazo = f("M96,206 C78,218 74,238 86,250 C102,254 122,248 130,240 C133,232 128,225 120,224 C114,212 106,205 96,206Z", C1) + l("M121,232 l8,-1 M119,239 l7,3", LO, 2.6)
    espejo = "translate(296 0) scale(-1 1)"
    (ax, ay), (bx, by) = pies
    return (sombra() + cuerpo + mover(pie, f"translate({ax:.1f} {ay:.1f})") + mover(mover(pie, espejo), f"translate({bx:.1f} {by:.1f})") + mandarina(148, 234, 27, 0) + brazo + mover(brazo, espejo) + mikan_cabeza(gesto, mira) + "".join(mandarina(x, y, 17, g) for x, y, g in torre or [(146, 0, -6)]))


# ---------- Fuyu: tiene frío hasta en enero ----------

N1, N2, N3 = "#e6f3fc", "#b3d3ee", "#8db1de"
BUFANDA, BUFANDA2 = "#ee6a6a", "#cc4a56"


def rodetes():
    rodete = o(74, 36, 31, 29, N1, L, G) + l("M58,46 C52,28 68,16 82,22 C94,28 90,44 78,44 C70,43 69,34 76,33", N3, 3.8) + l("M54,24 Q60,15 69,13", "#fff", 6)
    return rodete + mover(rodete, "translate(296 0) scale(-1 1)")


def fuyu_cabeza(gesto, mira=0):
    atras = ("M148,44 C88,44 44,82 42,132 C40,164 34,184 22,198 C40,205 60,203 76,196 L220,196 C236,203 256,205 274,198 C262,184 256,164 254,132 C252,82 208,44 148,44Z")
    flequillo = ("M47,140 C34,76 84,30 148,30 C212,30 262,76 249,140 C245,127 238,117 229,110 C223,119 213,125 200,127 C205,116 203,106 197,97 "
                 "C185,106 171,104 160,94 C154,88 151,81 150,72 C146,88 138,100 125,108 C112,116 98,119 83,119 C88,112 88,106 85,100 C71,109 57,122 47,140Z")
    mecha = "M50,108 C36,136 36,164 46,194 C54,188 58,180 60,172 C64,178 65,184 63,191 C76,178 77,150 68,122Z"
    espejo = "translate(296 0) scale(-1 1)"
    if gesto == "frio":
        ojos = ""
        for x, s in ((101, 1), (195, -1)):
            ojos += (o(x, 138, 23, 28, "#fff") + iris(x + s + mira, 139, "fuyu-iris", luz="#e9fbff") + o(x - 11 * s, 158, 8, 6, "#fff", e='opacity=".9"') + o(x + 1, 145, 3, 3, "#fff")
                     + f(f"M{x-29*s},{134} C{x-26*s},{114} {x-8*s},{103} {x+8*s},{106} C{x+17*s},{108} {x+22*s},{116} {x+24*s},{124} C{x+12*s},{113} {x-8*s},{112} {x-18*s},{127} L{x-22*s},{138}Z", LO, LO, 2.4)
                     + o(x - 22 * s, 166, 5, 6.5, "#a9e2fa", "#5fb0dc", 2.4))
        cejas = l("M82,102 Q96,93 110,90 M214,102 Q200,93 186,90", N3, 4.6)
    else:
        ojos, cejas = cerrados(146) if gesto == "dormida" else felices(), l("M86,104 Q99,95 112,100 M210,104 Q197,95 184,100", N3, 4.6)
    return (rodetes() + f(atras, "url(#fuyu-pelo)") + cara() + rubor("#ff8f94") + f("M143,157 Q148,153 153,157 Q148,162 143,157Z", "#ff8f94", "none", 0)
            + f(mecha, "url(#fuyu-pelo)") + mover(f(mecha, "url(#fuyu-pelo)"), espejo) + f(flequillo, N1)
            + f("M51,130 C45,98 60,64 88,47 C76,72 76,88 85,100 C71,109 58,120 51,130Z", N2, "none", 0, 'opacity=".6"')
            + f("M245,130 C253,96 238,64 210,47 C224,74 229,94 229,110 C238,116 243,123 245,130Z", N2, "none", 0, 'opacity=".6"')
            + l("M150,72 C150,60 149,50 147,40 M85,100 C85,86 90,74 99,64 M197,97 C197,84 192,72 184,62", N3, 3.4) + l("M108,60 Q116,52 127,48", "#fff", 8)
            + mover(l("M-10,0 H10 M-5,-8.700 L5,8.700 M5,-8.700 L-5,8.700", L, 9) + l("M-10,0 H10 M-5,-8.700 L5,8.700 M5,-8.700 L-5,8.700", "#7cc6f2", 4), "translate(220 88) rotate(12)")
            + ojos + cejas)


def bufanda():
    return (f("M196,196 C206,214 210,234 206,254 L230,250 C234,228 226,206 212,190Z", BUFANDA) + l("M208,240 L232,236", "#fff3ea", 6) + l("M209,256 v8 M217,255 v8 M225,253 v8", BUFANDA2, 4)
            + f("M80,166 C104,187 192,187 216,166 C230,178 228,200 210,208 C180,219 116,219 86,208 C68,200 66,178 80,166Z", BUFANDA)
            + l("M94,179 Q90,194 98,209 M124,186 Q121,200 126,214 M172,186 Q176,200 171,214 M202,179 Q207,194 199,209", "#fff3ea", 6) + l("M84,190 Q148,210 212,190", BUFANDA2, 3.4))


def placa(x, y, g):
    def ventilador(cx):
        aspas = "".join(mover(f("M0,-3 C2,-9 7,-13 12,-12 C12,-6 7,-1 0,0Z", "#8b90b5", "none", 0), f"rotate({a})") for a in range(0, 360, 60))
        return mover(o(0, 0, 17, 17, "#2f314a", L, 3.4) + aspas + o(0, 0, 4.6, 4.6, "#ff9f5a"), f"translate({cx} 0)")
    return mover(f("M-30,24 H18 V32 H-30Z", "#f1c550", L, 3.4) + f("M-46,-25 Q0,-29 46,-25 Q51,0 46,25 Q0,28 -46,25 Q-51,0 -46,-25Z", "#5a5e85") + ventilador(-21) + ventilador(21)
                 + l("M-36,-21 H36", "#ffb15e", 3), f"translate({x} {y}) rotate({g})")


def fuyu(gesto="frio", giro=0.0, con_placa=True, pies=((0, 0), (0, 0)), mira=0):
    manta = (f("M106,192 C72,208 50,240 46,266 C60,274 74,270 82,266 C96,278 118,278 130,268 C142,276 158,276 168,268 C180,278 202,278 214,266 C224,270 238,274 250,266 C246,240 224,208 190,192Z", "#9d93e0")
             + "".join(mover(f("M0,-6 L1.800,-1.800 L6,0 L1.800,1.800 L0,6 L-1.800,1.800 L-6,0 L-1.800,-1.800Z", "#ffe9a8", "none", 0), f"translate({x} {y}) scale({s})") for x, y, s in ((78, 246, 1.3), (96, 262, .9), (218, 262, 1), (232, 250, .8), (70, 260, .7))))
    zapatos = "".join(o(x + dx, 276 + dy, 17, 9, "#fff", L, G) + o(x + dx, 273 + dy, 4, 3, "#ffb3c0") for x, (dx, dy) in zip((118, 178), pies))
    calor = "".join(l(f"M{x},{y} q-6,-6 0,-12 q6,-6 0,-12", "#ff9f5a", 4) for x, y in ((36, 236), (20, 250), (262, 244), (277, 230)))
    temblor = l("M18,112 q-6,5 0,10 q6,5 0,10 M6,118 q-4,4 0,8 M278,112 q6,5 0,10 q-6,5 0,10 M290,118 q4,4 0,8", "#7cb8e8", 3.6)
    return (sombra() + zapatos + manta + (placa(146, 238, -4) + o(98, 243, 10, 9, PIEL, L, 4.2) + o(195, 237, 10, 9, PIEL, L, 4.2) if con_placa else "") + mover(fuyu_cabeza(gesto, mira), f"rotate({giro:.1f} 148 190)") + bufanda() + (calor if con_placa else "") + (temblor if gesto == "frio" else ""))


DEFS = {
    "nemu": degrade("nemu-iris", 114, 166, "#3e5c2d", "#8fae3f", "#f3e08a") + degrade("nemu-atras", 40, 180, T2, T3),
    "raika": degrade("raika-iris", 114, 166, "#11486f", "#22b3d3", "#b6fbe9") + degrade("raika-cola", 70, 225, Z1, "#7a4a86", ROSA) + degrade("raika-lado", 120, 188, Z1, Z1, ROSA),
    "mikan": "",
    "fuyu": degrade("fuyu-iris", 112, 166, "#234a92", "#4a9be8", "#b9f0ff") + degrade("fuyu-pelo", 90, 200, N1, N2, N3),
}


def svg(quien, dibujo, vista="-46 -40 388 330"):
    defs = DEF.replace("</defs>", DEFS[quien] + "</defs>")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vista}">{defs}<g filter="url(#mano)">{dibujo}</g></svg>\n'


if __name__ == "__main__":
    carpeta = Path(__file__).parent / "bocetos"
    carpeta.mkdir(exist_ok=True)
    otra_cara = {"nemu": nemu_cabeza("dormido"), "raika": raika_cabeza("furia"), "mikan": mikan_cabeza("paz") + mandarina(146, 0, 17, -6), "fuyu": fuyu_cabeza("feliz") + bufanda()}
    for hacer in (nemu, raika, mikan, fuyu):
        n = hacer.__name__
        (carpeta / f"{n}.svg").write_text(svg(n, hacer()), encoding="utf-8", newline="\n")
        (carpeta / f"{n}-cara.svg").write_text(svg(n, otra_cara[n], "-12 -40 320 290"), encoding="utf-8", newline="\n")
