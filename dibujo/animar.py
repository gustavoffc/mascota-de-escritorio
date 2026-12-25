"""Dibuja las escenas. Uso: python animar.py [escena...] → animaciones/*.png y animaciones.html.

Cada escena queda en una imagen con todos sus cuadros y fondo transparente. Cambiar la semilla del trazo
cada dos cuadros hace que la línea «respire», como en una animación hecha a mano.
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import elenco
import escenas as s
import moverse
from estilo import DEF

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CUADROS_POR_SEGUNDO = 12
ANCHO_MAXIMO = 3960
TODOS = DEF.replace("</defs>", "".join(elenco.DEFS.values()) + "</defs>")

UNO, DOS = (-60, -84, 416, 376), (-60, -90, 760, 382)
ESCALA = 360 / 476  # la misma en todas, para que nadie cambie de tamaño al empezar una escena
# nombre: (función, cuadros, vista)
ESCENAS = {
    "que-calor": (s.que_calor, 72, DOS),
    "sin-memoria": (s.sin_memoria, 72, UNO),
    "poca-bateria": (s.poca_bateria, 84, DOS),
    "sin-nadie": (s.sin_nadie, 84, (-60, -90, 1220, 384)),
    "merienda": (s.merienda, 54, UNO),
    "cabezazo": (s.cabezazo, 60, UNO),
    "lag": (s.fue_el_lag, 72, UNO),
    "torre": (s.torre_de_mandarinas, 84, (-50, -150, 800, 440)),
    "un-mate": (s.un_mate, 84, (-60, -90, 680, 382)),
    "parpadeo": (s.parpadeo, 78, DOS),
    "una-partida": (s.una_partida, 84, DOS),
    "abrazo": (s.abrazo, 84, (-60, -90, 660, 382)),
    "la-ola": (s.la_ola, 84, (-50, -100, 1380, 394)),
} | {f"mover-{quien}": (hacer, moverse.CUADROS, (-90, -110, 476, 406)) for quien, hacer in moverse.TODOS.items()}


def medidas(nombre):
    _, cuadros, (x, y, ancho, alto) = ESCENAS[nombre]
    px = round(ancho * ESCALA)
    columnas = ANCHO_MAXIMO // px
    return {"cuadros": cuadros, "ancho": px, "alto": round(px * alto / ancho), "columnas": columnas, "filas": -(-cuadros // columnas), "cps": CUADROS_POR_SEGUNDO,
            "pies": [round((148 - x) * ESCALA), round((274 - y) * ESCALA)]} | ({"tramos": moverse.TRAMOS} if nombre.startswith("mover-") else {})


def hoja(nombre, d):
    (hacer, cuadros, vista), px = ESCENAS[nombre], d["ancho"]
    dibujos = []
    for n in range(cuadros):
        trazo = n // 2 % 3
        defs = TODOS.replace('seed="4"', f'seed="{4 + trazo}"').replace('id="mano"', f'id="mano{trazo}"')
        dibujos.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{d["alto"]}" viewBox="{" ".join(map(str, vista))}">{defs}<g filter="url(#mano{trazo})">{hacer(n)}</g></svg>')
    return f'<meta charset="utf-8"><style>body{{margin:0;display:grid;grid-template-columns:repeat({d["columnas"]},{px}px)}}svg{{display:block}}</style>' + "".join(dibujos)


def fotografiar(nombre, destino, temporal):
    """Edge, sin ventana, pasa la hoja a una imagen con fondo transparente."""
    d = medidas(nombre)
    pagina = temporal / f"{nombre}.html"
    pagina.write_text(hoja(nombre, d), encoding="utf-8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    f"--user-data-dir={temporal / ('perfil-' + nombre)}", f"--window-size={d['ancho'] * d['columnas']},{d['alto'] * d['filas']}",
                    f"--screenshot={destino / (nombre + '.png')}", pagina.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


if __name__ == "__main__":
    aqui = Path(__file__).resolve().parent
    carpeta = aqui / "animaciones"
    carpeta.mkdir(parents=True, exist_ok=True)
    pedidas = sys.argv[1:] or list(ESCENAS)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, ThreadPoolExecutor(5) as hilos:
        list(hilos.map(lambda nombre: fotografiar(nombre, carpeta, Path(t)), pedidas))
    indice = json.dumps({nombre: medidas(nombre) for nombre in ESCENAS})
    (carpeta / "indice.json").write_text(indice + "\n", encoding="utf-8", newline="\n")
    plantilla = (aqui / "animaciones.plantilla.html").read_text(encoding="utf-8")
    (aqui / "animaciones.html").write_text(plantilla.replace("/*INDICE*/", indice).replace("/*ZONA*/", (aqui / "zona.js").read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
