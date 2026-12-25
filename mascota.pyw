"""Doble clic para que salgan a pasear por tus ventanas. Se cierran con clic derecho → Cerrar."""

import os
import sys
import traceback

aqui = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, aqui)

try:
    from programa.principal import correr
    correr()
except Exception:
    detalle = os.path.join(aqui, "error.txt")
    with open(detalle, "w", encoding="utf-8") as archivo:
        traceback.print_exc(file=archivo)
    from programa.ventana import avisar
    avisar(f"Algo falló y tuve que cerrar. El detalle quedó en:\n{detalle}")
