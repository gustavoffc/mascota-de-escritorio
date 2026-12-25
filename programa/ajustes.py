"""Lo que se elige en el menú y se recuerda para la próxima vez."""

import os

from .cuerpo import PASOS

NOMBRES = {quien: quien.capitalize() for quien in PASOS}
TAMAÑOS = {"Chicos": .75, "Medianos": 1.0, "Grandes": 1.3}
ARCHIVO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ajustes.txt")


class Ajustes:
    def __init__(self, texto=""):
        """Lo que no se entiende se ignora: un archivo roto no impide arrancar."""
        self.presentes, self.tamaño = list(NOMBRES), "Medianos"
        for clave, _, valor in (renglon.partition("=") for renglon in texto.splitlines()):
            if clave.strip() == "personajes":
                elegidos = [v.strip() for v in valor.split(",")]
                self.presentes = [q for q in NOMBRES if q in elegidos] or self.presentes
            elif clave.strip() == "tamaño" and valor.strip() in TAMAÑOS:
                self.tamaño = valor.strip()

    def __str__(self):
        return f"personajes={','.join(self.presentes)}\ntamaño={self.tamaño}\n"

    @classmethod
    def leer(cls, archivo=ARCHIVO):
        try:
            with open(archivo, encoding="utf-8") as a:
                return cls(a.read())
        except (OSError, UnicodeDecodeError):
            return cls()

    def guardar(self, archivo=ARCHIVO):
        try:
            with open(archivo, "w", encoding="utf-8") as a:
                a.write(str(self))
        except OSError:
            pass  # si no se puede guardar, las mascotas siguen andando igual

    def alternar(self, quien):
        """Entra o se va. El último no se puede ir así: para eso está «Cerrar»."""
        if quien not in self.presentes:
            self.presentes = [q for q in NOMBRES if q in self.presentes or q == quien]
        elif len(self.presentes) > 1:
            self.presentes.remove(quien)
