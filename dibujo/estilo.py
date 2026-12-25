"""El estilo del dibujo y Komugi, en varias poses. Uso: python estilo.py → bocetos/komugi-*.svg"""

from math import cos, pi, sin
from pathlib import Path

L = "#6a3b3c"       # línea marrón cálida, nunca negra
LO = "#43243a"      # pestañas
PIEL, PIEL2 = "#fff1e6", "#fbd0c0"
PELO, PELO2, PELO3 = "#fbe6b8", "#eec48d", "#f39c8c"
BUZO, BUZO2 = "#bcaaf0", "#9b86d6"
G = 4.6


def f(d, c, b=L, w=G, x=""):
    return f'<path d="{d}" fill="{c}" stroke="{b}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'


def l(d, c=L, w=3.4, x=""):
    return f(d, "none", c, w, x)


def o(x, y, rx, ry, c, b="none", w=0, e=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{b}" stroke-width="{w}" {e}/>'


def mover(s, t):
    return f'<g transform="{t}">{s}</g>'


def ojo(x, y, s, mira=0):
    """s = 1 el izquierdo, -1 el derecho (las pestañas van para afuera)."""
    blanco, borde, x = o(x, y, 23, 28, "#fff"), x, x + mira
    iris = (o(x + s, y + 1, 21.5, 27, "url(#iris)", LO, 2.4)
            + o(x + s, y - 3, 10, 14, "#3d1f52")
            + f(f"M{x-17+s},{y+10} Q{x+s},{y+34} {x+17+s},{y+10} Q{x+s},{y+20} {x-17+s},{y+10}Z", "#ffe0ee", "none", 0, 'opacity=".85"')
            + o(x - 8, y - 12, 8, 9.5, "#fff") + o(x + 10, y + 9, 4, 4.6, "#fff") + o(x + 9, y - 14, 2.4, 2.8, "#fff"))
    x = borde
    return (blanco + iris
            + f(f"M{x-32*s},{y-10} C{x-26*s},{y-14} {x-24*s},{y-20} {x-20*s},{y-24} C{x-8*s},{y-36} {x+14*s},{y-35} {x+23*s},{y-16} "
                f"C{x+12*s},{y-27} {x-6*s},{y-27} {x-17*s},{y-13} L{x-22*s},{y-2} L{x-24*s},{y-8} Z", LO, LO, 2.4)
            + l(f"M{x-8},{y+30} Q{x},{y+32} {x+8},{y+30}", LO, 2.6))


def mareados(giro=0.0):
    """Ojos de espiral, para después de un golpe."""
    vueltas = " ".join(f"L{r * cos(r * .62):.1f},{r * sin(r * .62) * 1.1:.1f}" for r in (k * .75 for k in range(1, 24)))
    return "".join(o(x, 139, 22, 25, "#fff", LO, 4.6) + mover(l(f"M0,0 {vueltas}", LO, 3.4), f"translate({x} 139) rotate({giro * s:.0f}) scale({s} 1)") for x, s in ((101, 1), (195, -1)))


def ojos(tipo, mira=0):
    a, b, y = 101, 195, 138
    if tipo == "cerrados":
        return l(f"M{a-20},{y+6} Q{a},{y+22} {a+20},{y+6}", LO, 5.6) + l(f"M{b-20},{y+6} Q{b},{y+22} {b+20},{y+6}", LO, 5.6) \
            + l(f"M{a-15},{y+12} l-6,5 M{a-6},{y+16} l-3,6", LO, 3.6) + l(f"M{b+15},{y+12} l6,5 M{b+6},{y+16} l3,6", LO, 3.6)
    if tipo == "felices":
        return l(f"M{a-20},{y+9} Q{a-1},{y-18} {a+19},{y+8}", LO, 6.2) + l(f"M{b-19},{y+8} Q{b+1},{y-18} {b+20},{y+9}", LO, 6.2)
    if tipo == "susto":
        return l(f"M{a-19},{y-13} L{a+16},{y+3} L{a-19},{y+18}", LO, 6.4) + l(f"M{b+19},{y-13} L{b-16},{y+3} L{b+19},{y+18}", LO, 6.4)
    if tipo == "cansados":
        return f'<g clip-path="url(#medio)">{ojo(a, y, 1)}{ojo(b, y, -1)}</g>' + l(f"M{a-27},{y+1} Q{a},{y-9} {a+23},{y-4}", LO, 6.2) + l(f"M{b+27},{y+1} Q{b},{y-9} {b-23},{y-4}", LO, 6.2)
    if tipo == "mareados":
        return mareados(mira)
    return ojo(a, y, 1, mira) + ojo(b, y, -1, mira)


def rubor():
    return "".join(o(x, 171, 15, 7.5, "#ff9a98", e='opacity=".55"')
                   + "".join(l(f"M{x-7+n*7},167 l-3,8", "#e8696f", 2.6, 'opacity=".8"') for n in range(3)) for x in (80, 216))


def boca(tipo):
    if tipo == "gatito":
        return f("M134,164 Q141,168 148,163 Q155,168 162,164 C162,177 156,183 148,183 C140,183 134,177 134,164Z", "#c9445a", L, 3.4) \
            + f("M140,178 Q148,170 156,178 Q148,184 140,178Z", "#ff9aa2", "none", 0) + f("M152,167 l3.500,5.500 l4,-6Z", "#fff", "none", 0)
    if tipo == "grito":
        return f("M126,163 Q148,154 170,163 C172,182 160,190 148,190 C136,190 124,182 126,163Z", "#c9445a", L, 4) \
            + f("M134,183 C140,174 156,174 162,183 C156,189 140,189 134,183Z", "#ff9aa2", "none", 0) \
            + f("M157,161 l4,7 l5,-6Z", "#fff", "none", 0)
    if tipo == "zzz":
        return o(148, 170, 5.5, 4.5, "#c9445a", L, 3)
    if tipo == "uff":
        return f("M136,170 C138,161 158,161 160,170 C160,180 154,184 148,184 C142,184 136,180 136,170Z", "#c9445a", L, 3.4) + f("M142,176 C142,190 146,194 150,194 C155,194 158,188 156,176Z", "#ff9aa2", L, 2.6)
    if tipo == "masticando":
        return l("M141,166 Q148,172 155,166", L, 3.6)
    return ""


CARA = "M58,124 C56,78 98,58 148,58 C200,58 240,78 238,124 C237,168 200,186 148,186 C96,186 59,168 58,124Z"


def cabeza(o_, b_, extra="", ceja=0, mechones=0, mira=0):
    flequillo = ("M47,134 C36,74 84,30 148,30 C214,30 262,74 249,134 C245,124 240,116 233,109 C230,117 223,122 212,123 "
                 "C216,112 214,102 208,92 C200,107 186,115 168,116 C177,104 179,94 176,82 C164,101 143,113 117,114 "
                 "C125,106 128,97 126,89 C114,103 98,111 84,112 C86,107 86,102 84,97 C70,105 56,118 47,134Z")
    mechon_i = "M50,104 C34,136 31,170 42,212 C50,206 55,199 58,189 C61,196 61,203 59,210 C73,194 76,160 66,120Z"
    mechon_d = "M246,104 C262,136 264,166 252,204 C245,199 241,192 238,184 C235,192 236,198 238,206 C223,190 220,158 230,120Z"
    return (l("M148,34 C138,14 152,-6 178,-3", L, 13) + l("M178,-3 C190,-2 192,8 184,12", L, 10)
            + l("M148,36 C138,14 152,-6 178,-3", PELO, 5.5) + l("M176,-3 C188,-2 190,7 184,11", PELO, 3.4)
            + f(CARA, PIEL) + f("M64,108 C96,136 204,136 232,106 L236,70 H60Z", PIEL2, "none", 0, 'opacity=".7" clip-path="url(#cara)"')
            + rubor() + boca(b_)
            + mover(f(mechon_i, "url(#mecha)"), f"rotate({mechones} 54 112)") + mover(f(mechon_d, "url(#mecha)"), f"rotate({-mechones} 242 112)")
            + f(flequillo, PELO)
            + f("M50,126 C44,98 58,66 84,47 C74,70 74,86 84,97 C70,105 58,114 50,126Z", PELO2, "none", 0, 'opacity=".55"')
            + f("M246,126 C254,96 240,66 214,47 C228,72 232,92 233,109 C239,115 243,120 246,126Z", PELO2, "none", 0, 'opacity=".55"')
            + l("M176,82 C174,68 168,58 161,50", PELO2, 3.6) + l("M126,89 C125,76 129,64 137,55", PELO2, 3.6) + l("M208,92 C206,80 202,70 196,62", PELO2, 3.6)
            + l("M82,76 Q89,62 102,53", "#fff", 9) + l("M112,48 l5,-2", "#fff", 8) + l("M180,47 Q190,51 198,57", "#fff", 7)
            + ojos(o_, mira) + extra
            + l(f"M87,{99-ceja} Q99,{92-ceja} 112,{97-ceja}", "#a9683f", 4) + l(f"M184,{97-ceja} Q197,{92-ceja} 209,{99-ceja}", "#a9683f", 4)
            + mover(medialuna(0, 0, 0), "translate(226 78) rotate(38) scale(.72)"))


def pelo_atras(vuela=False):
    if vuela:  # al caer, el pelo queda para arriba
        return (f("M148,150 C96,190 46,168 34,128 C22,120 8,104 4,84 C16,92 26,94 34,92 C22,76 14,52 18,28 C30,46 42,54 54,56 C48,40 50,20 62,4 C68,26 84,38 100,44 "
                  "L196,44 C212,38 228,24 232,2 C246,18 250,38 244,56 C256,52 268,42 278,26 C284,50 276,74 264,92 C272,93 282,90 293,82 C290,104 276,120 262,128 C250,168 200,190 148,150Z", "url(#vuelo)")
                + l("M34,92 C40,102 46,108 54,112", "#d9806f", 3.4) + l("M264,92 C258,102 252,108 244,112", "#d9806f", 3.4))
    return (f("M148,48 C92,48 48,84 46,130 C44,168 34,196 12,220 C24,222 34,218 42,211 C40,232 32,247 18,259 C42,261 58,253 68,239 "
              "C70,252 66,263 58,273 C82,273 100,261 108,240 L192,240 C200,259 218,271 242,272 C233,263 229,251 230,238 "
              "C241,251 258,258 280,256 C267,245 259,230 256,210 C264,217 274,220 286,218 C264,194 254,166 250,130 C246,84 204,48 148,48Z", "url(#largo)")
            + l("M42,211 C46,198 48,188 48,176", "#d9806f", 3.4) + l("M256,210 C252,198 250,188 250,176", "#d9806f", 3.4)
            + l("M68,239 C72,228 73,218 72,206", "#d9806f", 3.4) + l("M230,238 C226,228 225,218 226,206", "#d9806f", 3.4))


def media(x, y, ang, w=17):
    return mover(f(f"M{-w/2},-30 L{-w/2},0 Q0,9 {w/2},0 L{w/2},-30Z", PIEL) + f(f"M{-w/2-1},-13 L{-w/2-3},2 Q0,14 {w/2+3},2 L{w/2+1},-13 Q0,-8 {-w/2-1},-13Z", "#fff")
                 + l(f"M{-w/2},-7 Q0,-2 {w/2},-7", "#f39c8c", 3), f"translate({x} {y}) rotate({ang})")


def buzo(d):
    return f(d, BUZO)


def manga(d, puño, mano):
    return o(*mano, 9, 8, PIEL, L, 4.4) + f(d, BUZO, "none", 0) + l(d.rstrip("Z"), L, G) + l(puño, BUZO2, 5)


def medialuna(x, y, g):
    return mover(f("M-28,8 C-30,-12 -12,-22 0,-22 C14,-22 30,-12 28,8 C24,12 18,11 15,6 C12,-1 6,-4 0,-4 C-6,-4 -12,-1 -15,6 C-18,11 -24,12 -28,8Z", "#f3b04f")
                 + l("M-14,-17 L-10,-3", "#c97a2b", 3.4) + l("M0,-21 L0,-6", "#c97a2b", 3.4) + l("M14,-17 L10,-3", "#c97a2b", 3.4)
                 + l("M-21,-7 Q-19,-11 -16,-13", "#ffe3a6", 3.6), f"translate({x} {y}) rotate({g})")


def parada():
    cuerpo = buzo("M118,180 C104,196 97,220 98,242 Q148,256 200,242 C201,220 194,196 180,180Z") + l("M100,237 Q148,250 198,237", BUZO2, 5)
    return (pelo_atras() + media(130, 272, 4) + media(168, 270, -12) + cuerpo
            + manga("M118,188 C100,194 82,210 74,230 C78,243 94,246 104,238 C109,224 117,214 126,207Z", "M78,231 Q87,241 102,236", (85, 243))
            + mover(cabeza("abiertos", "gatito"), "rotate(-5 148 186)")
            + o(250, 158, 10, 9, PIEL, L, 4) + f("M180,190 C196,196 208,192 218,180 C224,172 229,166 236,160 C249,160 260,169 261,180 C250,200 226,216 186,214Z", BUZO, "none", 0) + l("M180,190 C196,196 208,192 218,180 C224,172 229,166 236,160 C249,160 260,169 261,180 C250,200 226,216 186,214", L, G)
            + l("M239,163 Q252,166 258,178", BUZO2, 4.6)
            + l("M272,146 q7,-6 6,-15 M266,137 q4,-4 3,-9", BUZO2, 4))


def sentada():
    cuerpo = buzo("M112,184 C98,202 90,226 92,250 Q148,266 206,250 C208,226 198,202 186,184Z")
    migas = o(122, 178, 2.4, 2.2, "#c97a2b") + o(178, 181, 2.2, 2, "#c97a2b") + o(116, 171, 1.8, 1.8, "#c97a2b")
    return (o(150, 272, 118, 12, "#5a4a78", e='opacity=".16"') + pelo_atras() + cuerpo
            + media(104, 268, 58, 20) + media(196, 268, -58, 20)
            + mover(cabeza("felices", "masticando", migas), "rotate(-4 148 180)")
            + medialuna(149, 190, -5)
            + o(121, 197, 9, 8, PIEL, L, 4.4) + o(177, 196, 9, 8, PIEL, L, 4.4)
            + f("M104,200 C94,212 92,226 100,232 C112,232 124,220 127,206 C122,196 112,194 104,200Z", BUZO) + l("M125,209 Q118,200 108,200", BUZO2, 4.6)
            + f("M194,199 C205,211 207,225 199,231 C187,231 175,219 171,205 C176,195 187,193 194,199Z", BUZO) + l("M173,208 Q180,199 190,199", BUZO2, 4.6))


def volando():
    cuerpo = buzo("M116,180 C108,198 102,218 103,236 Q148,250 195,236 C196,218 190,198 182,180Z") + l("M105,231 Q148,245 193,231", BUZO2, 5)
    return pelo_atras(True) + media(124, 262, 26) + media(178, 258, -34) + cuerpo \
        + manga("M118,196 C98,196 72,190 56,178 C48,186 48,198 56,205 C76,216 102,220 120,214Z", "M58,180 Q50,190 58,203", (47, 189)) \
        + manga("M180,196 C200,194 224,186 240,172 C249,179 250,191 243,199 C224,212 198,219 180,214Z", "M238,174 Q247,184 241,197", (251, 183)) \
        + cabeza("susto", "grito", ceja=5, mechones=138)


def dormida(zetas=True):
    cuerpo = buzo("M108,196 C92,212 84,234 88,254 Q148,268 210,254 C212,234 204,212 190,196Z")
    cuerpo += l("M92,249 Q148,262 206,249", BUZO2, 5)
    zz = l("M250,60 h16 l-16,18 h16", "#8f7fd0", 5) + l("M272,28 h11 l-11,13 h11", "#8f7fd0", 4)
    return (o(150, 272, 118, 12, "#5a4a78", e='opacity=".16"') + pelo_atras() + cuerpo + media(108, 270, 62, 20) + media(192, 270, -62, 20)
            + manga("M104,212 C94,222 92,240 102,248 C116,250 130,246 136,238 C134,226 120,214 104,212Z", "M134,240 Q132,228 124,222", (138, 244))
            + manga("M194,212 C206,222 208,240 198,248 C184,250 168,246 162,238 C164,226 178,214 194,212Z", "M164,240 Q166,228 174,222", (160, 244))
            + mover(cabeza("cerrados", "zzz", l("M154,173 q3,8 0,11 q-5,2 -4,-4Z", "#8fd3f5", 3.4)), "translate(0 16) rotate(7 148 180)") + (zz if zetas else ""))


DEF = f"""<defs>
<linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset=".1" stop-color="#4d2a78"/><stop offset=".55" stop-color="#a062d6"/><stop offset="1" stop-color="#ffa3cb"/></linearGradient>
<linearGradient id="vuelo" gradientUnits="userSpaceOnUse" x1="0" y1="130" x2="0" y2="10"><stop offset="0" stop-color="{PELO2}"/><stop offset="1" stop-color="{PELO3}"/></linearGradient>
<linearGradient id="largo" gradientUnits="userSpaceOnUse" x1="0" y1="110" x2="0" y2="262"><stop offset="0" stop-color="{PELO2}"/><stop offset="1" stop-color="{PELO3}"/></linearGradient>
<linearGradient id="mecha" gradientUnits="userSpaceOnUse" x1="0" y1="130" x2="0" y2="212"><stop offset="0" stop-color="{PELO}"/><stop offset="1" stop-color="{PELO3}"/></linearGradient>
<clipPath id="medio"><path d="M0,133 H300 V230 H0Z"/></clipPath>
<clipPath id="cara"><path d="{CARA}"/></clipPath>
<filter id="mano" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="4.500" xChannelSelector="R" yChannelSelector="G"/></filter>
</defs>"""


def svg(dibujo):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -24 360 312">{DEF}<g filter="url(#mano)">{dibujo}</g></svg>\n'


if __name__ == "__main__":
    carpeta = Path(__file__).parent / "bocetos"
    carpeta.mkdir(exist_ok=True)
    for hacer in (parada, sentada, volando, dormida):
        (carpeta / f"komugi-{hacer.__name__}.svg").write_text(svg(hacer()), encoding="utf-8", newline="\n")
