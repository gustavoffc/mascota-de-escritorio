"""Achica los dibujos para el escritorio: `python empaquetar.py [escena...]` después de `python animar.py`.

Recorta lo vacío de cada cuadro, guarda una sola vez los repetidos y los deja comprimidos.
"""

import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

aqui = Path(__file__).resolve().parent
raiz = aqui.parent
sys.path.insert(0, str(raiz))
from programa import gdiplus

BORDE = 1  # un punto vacío alrededor, para que al girar no queden dientes


def recortar(puntos, fila, x, y, ancho, alto):
    """El pedazo con dibujo: (izquierda, arriba, ancho, alto, bytes)."""
    filas = [puntos[(y + j) * fila + x * 4:(y + j) * fila + (x + ancho) * 4] for j in range(alto)]
    usadas = []
    for j, f in enumerate(filas):
        alfa = f[3::4]
        if any(alfa):
            usadas.append((j, len(alfa) - len(alfa.lstrip(b"\0")), len(alfa.rstrip(b"\0"))))
    arriba, abajo = max(0, usadas[0][0] - BORDE), min(alto, usadas[-1][0] + 1 + BORDE)
    izq, der = max(0, min(u[1] for u in usadas) - BORDE), min(ancho, max(u[2] for u in usadas) + BORDE)
    return izq, arriba, der - izq, abajo - arriba, b"".join(f[izq * 4:der * 4] for f in filas[arriba:abajo])


def empaquetar(nombre, d):
    ancho, _, puntos = gdiplus.leer(str(aqui / f"animaciones/{nombre}.png"))
    vistos, recortes, orden, bulto = {}, [], [], b""
    for n in range(d["cuadros"]):
        *caja, dibujo = recortar(puntos, ancho * 4, n % d["columnas"] * d["ancho"], n // d["columnas"] * d["alto"], d["ancho"], d["alto"])
        clave = (*caja, dibujo)
        if clave not in vistos:
            vistos[clave] = len(recortes)
            chico = zlib.compress(dibujo, 9)
            recortes.append([*caja, len(bulto), len(chico)])
            bulto += chico
        orden.append(vistos[clave])
    datos = {k: d[k] for k in ("cps", "pies", "tramos") if k in d} | {"orden": orden, "recortes": recortes}
    destino = raiz / f"programa/dibujos/{nombre.removeprefix('mover-')}.dat"
    destino.parent.mkdir(exist_ok=True)
    destino.write_bytes(json.dumps(datos).encode() + b"\n" + bulto)
    sin_comprimir = sum(r[2] * r[3] * 4 for r in recortes)
    return (f"{nombre}: {len(recortes)} cuadros distintos, {len(bulto) / 1e6:.1f} MB (abiertos serían {sin_comprimir / 1e6:.0f})")


if __name__ == "__main__":
    indice = json.loads((aqui / "animaciones/indice.json").read_text(encoding="utf-8"))
    pedidas = sys.argv[1:] or list(indice)
    with ProcessPoolExecutor(5) as procesos:
        for resumen in procesos.map(empaquetar, pedidas, [indice[p] for p in pedidas]):
            print(resumen)
