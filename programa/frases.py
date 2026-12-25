"""Cómo lo dice cada uno. El primer renglón tiene su carácter; los otros, el dato y qué hacer."""

from .culpable import NO_SE_CIERRAN

ACUSA = {  # mientras pasa, y cuando ya pasó
    "komugi": ("¡Es {}!", "¡Fue {}!"),
    "nemu": ("mmm… es {}", "mmm… fue {}"),
    "raika": ("¡La culpa es de {}!", "¡La culpa fue de {}!"),
    "mikan": ("Es {}. Y bueno.", "Fue {}. Ya está."),
    "fuyu": ("Es {}… brrr", "Fue {}… brrr"),
}
NO_SE = {"komugi": "¡No encuentro al culpable!", "nemu": "mmm… ni idea", "raika": "¡Por una vez no sé!", "mikan": "No sé. Pasa.", "fuyu": "No sé… brrr"}
BIEN = {"komugi": "¡Todo bien!", "nemu": "todo tranqui…", "raika": "¡Todo bajo control!", "mikan": "Todo bien.", "fuyu": "Todo bien, pero hace frío"}
INVITA = ["¿Querés saber por qué?", "Haceme clic."]
JUNTO = "\u00a0"  # un espacio que no se corta: el número y su unidad van en el mismo renglón


def numero(n, decimales=0):
    return f"{n:.{decimales}f}".replace(".", ",")


def _corto(nombre, largo=30):
    return nombre if len(nombre) <= largo else nombre[:largo - 1].rstrip() + "…"


def _de(texto):
    """«de el antivirus» no se dice."""
    return texto.replace("de el ", "del ")


def bien(quien, caso):
    if not caso or not caso.nombre:
        return [BIEN[quien]]
    return [BIEN[quien], _de(f"El que más memoria usa es {_corto(caso.nombre)}: {numero(caso.cuanto, 1)}{JUNTO}GB de {numero(caso.dato)}.")]


def culpa(quien, escena, caso, sigue):
    """Los renglones del globo para lo que encontró el detective."""
    if not caso:
        return [NO_SE[quien], "Dame unos segundos y preguntame de nuevo."]
    nombre = _corto(caso.nombre)
    paso = "Ya pasó: se enfría sola." if escena == "que-calor" else "Ya pasó."
    if not caso.claro and not sigue:
        return [NO_SE[quien], "Era un poco de cada uno.", paso]
    if not caso.claro:
        if escena == "sin-memoria":
            return [NO_SE[quien], f"No es un programa solo. El que más usa es {nombre}: {numero(caso.cuanto, 1)}{JUNTO}GB."]
        if escena == "que-calor":
            return [NO_SE[quien], "Nadie está exigiendo la compu. Fijate que no tenga tapada la ventilación."]
        return [NO_SE[quien], "Ningún programa gasta de más.", "¡Enchufame!"]
    usa, fijo = "usa" if sigue else "usaba", caso.nombre in NO_SE_CIERRAN
    primero = _de(ACUSA[quien][not sigue].format(nombre))
    if caso.que == "memoria":
        dato, consejo = f"{usa.capitalize()} {numero(caso.cuanto, 1)}{JUNTO}GB de {numero(caso.dato)}.", "Si lo cerrás, se libera."
    elif escena == "que-calor":
        parte = "la placa de video" if caso.que == "placa" else "el procesador"
        dato = f"{usa.capitalize()} {parte} al {numero(caso.cuanto)}{JUNTO}%, a {numero(caso.dato)}{JUNTO}°C." if caso.que == "placa" else f"{usa.capitalize()} {parte} al {numero(caso.cuanto)}{JUNTO}%."
        consejo = "Bajale los gráficos o dale un descanso." if caso.que == "placa" else "Dale un descanso."
    else:
        dato, consejo = f"Es el que más hace trabajar al procesador: {numero(caso.cuanto)}{JUNTO}%.", "Cerralo o enchufame."
        if not sigue:
            dato = dato.replace("Es", "Era", 1).replace("hace", "hacía")
    if fijo:
        consejo = "Eso no se cierra: esperá un rato." if escena != "poca-bateria" else "Eso no se cierra: ¡enchufame!"
    return [primero, dato, consejo if sigue else paso]
