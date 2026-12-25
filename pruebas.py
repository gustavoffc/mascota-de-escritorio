"""Las reglas, sin abrir ninguna ventana: `python pruebas.py`."""

import os
import random
import tempfile
import unittest

from programa import culpable, frases
from programa.ajustes import NOMBRES, Ajustes
from programa.culpable import Caso, Detective
from programa.cuerpo import ALTO, MEDIO, PASOS, Cuerpo, Mundo, Piso
from programa.dibujos import Album
from programa.director import ESCENAS, TRANQUILAS, UNIDAD, Director, Umbral, buscar_lugar, sigue_en_pie
from programa.escritorio import armar, borde_visible
from programa.principal import Agarre
from programa.procesos import Foto, Proceso, sacar_foto
from programa.sentidos import Lectura


def mundo(*ventanas):
    return Mundo([*ventanas, Piso(1000, 0, 1600)], 0, 1600, 0, 1000)


def pasar(c, segundos, m):
    for _ in range(int(segundos * 60)):
        c.avanzar(1 / 60, m)


class Reglas(unittest.TestCase):
    def test_cae_sobre_la_ventana_y_no_la_atraviesa(self):
        m, c = mundo(Piso(500, 200, 700)), Cuerpo("komugi", 400, 100, semilla=1)
        for _ in range(150):
            c.avanzar(1 / 60, m)
            self.assertLessEqual(c.y, 500)
        self.assertEqual(c.y, 500)
        self.assertNotEqual(c.modo, "aire")

    def test_si_la_ventana_se_cierra_se_cae_al_suelo(self):
        c = Cuerpo("nemu", 400, 499, semilla=1)
        pasar(c, .3, mundo(Piso(500, 200, 700)))
        self.assertEqual(c.y, 500)
        c.avanzar(.016, mundo())
        self.assertEqual(c.modo, "aire")
        pasar(c, 3, mundo())
        self.assertEqual(c.y, 1000)

    def test_mil_tiros_locos_terminan_parados_y_adentro(self):
        m, azar = mundo(Piso(700, 300, 800), Piso(400, 600, 1100)), random.Random(5)
        for n in range(1000):
            c = Cuerpo(list(PASOS)[n % 5], azar.uniform(60, 1540), azar.uniform(150, 1000), azar.choice([.75, 1, 1.5, 2]), n)
            c.soltar(azar.uniform(-1, 1) * 10 ** azar.randint(2, 9), azar.uniform(-1, 1) * 10 ** azar.randint(2, 9))
            t = 0
            while c.modo == "aire":
                giro = c.giro
                c.avanzar(.016, m)
                t += .016
                self.assertTrue(0 <= c.x <= 1600 and c.y <= 1000, (n, c.x, c.y))
                self.assertLess(t, 15, f"el tiro {n} no para")
            self.assertLess(abs(giro), 25, "aparece parada de golpe")
            self.assertEqual(c.giro, 0)

    def test_un_tiron_de_la_compu_no_la_hace_atravesar_el_piso(self):
        c = Cuerpo("raika", 800, 480, semilla=1)
        c.soltar(0, 2400)
        c.avanzar(30, mundo(Piso(500, 0, 1600)))
        self.assertLessEqual(c.y, 500)

    def test_paseando_una_hora_usan_las_ventanas_y_nunca_se_pierden(self):
        m = mundo(Piso(700, 300, 800), Piso(400, 600, 1100))
        for quien in PASOS:
            c, en = Cuerpo(quien, 800, 990, semilla=7), {}
            for _ in range(3600 * 15):
                c.avanzar(1 / 15, m)
                self.assertTrue(MEDIO - 1 <= c.x <= 1601 - MEDIO and c.y <= 1000)
                if c.modo != "aire":
                    en[c.y] = en.get(c.y, 0) + 1
            self.assertEqual(set(en), {400, 700, 1000}, quien)

    def test_si_se_achica_la_pantalla_vuelve_adentro(self):
        c = Cuerpo("mikan", 1500, 1000, semilla=1)
        pasar(c, .5, mundo())
        pasar(c, 3, Mundo([Piso(600, 0, 800)], 0, 800, 0, 600))
        self.assertTrue(c.x <= 800 and c.y == 600)

    def test_agarrada_no_se_cae(self):
        c = Cuerpo("fuyu", 400, 300)
        c.agarrar()
        pasar(c, 2, mundo())
        self.assertEqual((c.x, c.y, c.modo), (400, 300, "agarrada"))

    def test_con_el_dedo_encima_no_se_escapa_caminando(self):
        c = Cuerpo("raika", 400, 1000, semilla=2)
        pasar(c, 1, mundo())
        c.pasar("camina")
        c.esperar()
        x = c.x
        pasar(c, 5, mundo())
        self.assertEqual((c.x, c.modo), (x, "quieta"))


class Juntarse(unittest.TestCase):
    def test_llegan_a_su_lugar_desde_cualquier_parte(self):
        ventanas = Piso(700, 300, 800), Piso(400, 600, 1100), Piso(550, 1150, 1500), Piso(400, 1250, 1450)
        m, azar = mundo(*ventanas), random.Random(3)
        for n in range(600):
            escala = azar.choice([.75, 1, 1.5])
            c = Cuerpo(list(PASOS)[n % 5], azar.uniform(60, 1540), azar.uniform(150, 1000), escala, n)
            c.soltar(azar.uniform(-900, 900), azar.uniform(-900, 900))
            pasar(c, azar.uniform(0, 5), m)
            piso = azar.choice(m.pisos)
            x = azar.uniform(max(piso.a, MEDIO * escala) + 30, min(piso.b, 1600 - MEDIO * escala) - 30)
            c.ir(x, piso)
            t = 0
            while not c.llego:
                c.avanzar(1 / 60, m)
                t += 1 / 60
                self.assertLess(t, 11, (n, c.x, c.y, c.modo, x, piso))
                self.assertTrue(0 <= c.x <= 1600 and c.y <= 1000)
            pasar(c, 3, m)
            self.assertTrue(c.llego and c.x == x and c.mira == 1, "espera a los demás sin moverse")
            c.liberar()
            pasar(c, 30, m)
            self.assertNotEqual(c.x, x, "después sigue paseando")

    def test_si_lo_agarran_se_olvida_de_la_cita(self):
        c = Cuerpo("nemu", 400, 1000, semilla=1)
        c.ir(1200, Piso(1000, 0, 1600))
        pasar(c, .5, mundo())
        c.agarrar()
        self.assertIsNone(c.cita)

    def test_las_escenas_entran_enteras_en_el_piso_elegido(self):
        m = Mundo([Piso(700, 300, 900), Piso(120, 0, 2560), Piso(1368, 0, 2560)], 0, 2560, 0, 1368)
        for nombre, escena in ESCENAS.items():
            for escala in (.75, 1.5, 1.95):
                x, piso = buscar_lugar(nombre, m, escala, {q: (600, 700) for q in escena.lugares})
                fin = x + max(escena.lugares.values()) * UNIDAD * escala
                self.assertTrue(piso.a < x and fin < piso.b and piso.y != 120, (nombre, escala))
                self.assertTrue(sigue_en_pie(nombre, x, piso, m, escala))
                self.assertFalse(sigue_en_pie(nombre, x, piso, m._replace(pisos=[]), escala))
        self.assertEqual(buscar_lugar("merienda", m, 1.5, {"komugi": (600, 700)})[1].y, 700, "la hace donde está parada")
        self.assertIsNone(buscar_lugar("la-ola", Mundo([Piso(600, 0, 500)], 0, 500, 0, 600), 1.5, {q: (0, 0) for q in PASOS}))


class QueEscena(unittest.TestCase):
    NORMAL = Lectura(50, 60, None)

    def director(self, *lecturas):
        d = Director(0, 1)
        for lectura in lecturas:
            d.sentir(lectura)
        return d

    def test_el_umbral_no_titila(self):
        u = Umbral(80, 74)
        def leer(*valores):
            for v in valores:
                u.leer(v)
            return u.activo
        self.assertFalse(leer(85, 85, 60, 85, 85), "un pico corto no cuenta")
        self.assertTrue(leer(85))
        self.assertTrue(leer(78, 75), "bajó un poco: sigue")
        self.assertFalse(leer(73))
        self.assertFalse(leer(None))

    def test_cada_estado_tiene_su_escena(self):
        for lectura, nombre in ((Lectura(85, 60, None), "que-calor"), (Lectura(50, 93, None), "sin-memoria"), (Lectura(None, 60, 15), "poca-bateria")):
            d = self.director(*[lectura] * 3)
            self.assertEqual(d.elegir(1, PASOS), nombre)
            d.termino(nombre, 10)
            self.assertIsNone(d.elegir(11, PASOS), "no la repite enseguida")
            self.assertEqual(d.elegir(10 + ESCENAS[nombre].repite, PASOS), nombre, "si sigue igual, vuelve")
        self.assertIsNone(self.director(*[Lectura(50, 60, 60)] * 3).elegir(1, PASOS))

    def test_sin_nadie_le_gana_a_todo(self):
        d = self.director(*[Lectura(90, 95, 5)] * 3)
        d.solos = True
        self.assertEqual(d.elegir(1, PASOS), "sin-nadie")
        self.assertIsNone(d.elegir(1, ["komugi"]))

    def test_despues_de_jugar(self):
        d = self.director(self.NORMAL)
        d.volver(60)
        self.assertIsNone(d.elegir(1, PASOS), "fue un ratito")
        d.volver(900)
        self.assertEqual(d.elegir(1, PASOS), "lag")
        self.assertIsNone(d.elegir(2, PASOS), "una sola vez")
        d = self.director(*[Lectura(88, 60, None)] * 3)
        d.volver(900)
        self.assertEqual(d.elegir(1, PASOS), "que-calor")

    def test_tranquilos_pasan_todas_antes_de_repetir(self):
        d, ahora, vistas = self.director(self.NORMAL), 0, []
        self.assertIsNone(d.elegir(0, PASOS), "primero los deja pasear")
        while len(vistas) < len(TRANQUILAS) * 6:
            ahora += 5
            nombre = d.elegir(ahora, PASOS)
            if nombre:
                vistas.append((ahora, nombre))
                d.termino(nombre, ahora)
        nombres = [n for _, n in vistas]
        for j in range(0, len(nombres), len(TRANQUILAS)):
            self.assertEqual(set(nombres[j:j + len(TRANQUILAS)]), set(TRANQUILAS))
        self.assertTrue(all(a != b for a, b in zip(nombres, nombres[1:])))
        self.assertTrue(all(85 <= b[0] - a[0] <= 220 for a, b in zip(vistas, vistas[1:])), "ni muy seguido ni muy de vez en cuando")

    def test_con_pocos_solo_salen_las_suyas(self):
        d, ahora, vistas = self.director(self.NORMAL), 0, set()
        for _ in range(2000):
            ahora += 5
            nombre = d.elegir(ahora, ["komugi", "nemu"])
            if nombre:
                vistas.add(nombre)
                d.termino(nombre, ahora)
        self.assertEqual(vistas, {"merienda", "cabezazo", "un-mate"})
        self.assertIsNone(self.director(self.NORMAL).elegir(999, ["mikan"]))


GB = 2 ** 30


def foto(cuando, **programas):
    """Cada programa es una lista de (pid, padre, GB, segundos de procesador)."""
    return Foto(cuando, {pid: Proceso(exe.replace("_", ".") if "_" in exe else exe + ".exe", padre, 1, int(gb * GB), int(seg * 1e7))
                         for exe, varios in programas.items() for pid, padre, gb, seg in varios})


class Culpable(unittest.TestCase):
    def setUp(self):
        culpable._nombres.update({"chrome.exe": "Google Chrome", "juego.exe": "Juego", "otro.exe": "Otro", "app.exe": "App"})

    def test_suma_todas_las_partes_del_mismo_programa(self):
        f = foto(0, juego=[(1, 0, 3, 0)], chrome=[(2, 0, 1.5, 0), (3, 2, 1.5, 0), (4, 2, 1, 0)])
        caso = culpable.por_memoria(f, 16 * GB, 0)
        self.assertEqual((caso.nombre, caso.cuanto, caso.claro), ("Google Chrome", 4, True))

    def test_si_ninguno_se_destaca_no_acusa_a_nadie(self):
        self.assertFalse(culpable.por_memoria(foto(0, juego=[(1, 0, 1, 0)], otro=[(2, 0, 1.2, 0)]), 16 * GB, 0).claro)

    def test_la_memoria_comprimida_no_es_un_programa(self):
        f = Foto(0, {1: Proceso("Memory Compression", 0, 1, 9 * GB, 0), 2: Proceso("juego.exe", 0, 1, 3 * GB, 0)})
        self.assertEqual(culpable.por_memoria(f, 16 * GB, 0).nombre, "Juego")

    def test_las_ventanas_web_son_de_quien_las_abrio(self):
        f = foto(0, app=[(1, 0, .1, 0)], msedgewebview2=[(2, 1, 2, 0), (3, 2, 2, 0)])
        self.assertEqual(culpable.por_memoria(f, 16 * GB, 0).nombre, "App")
        solas = foto(0, msedgewebview2=[(2, 99, 2, 0), (3, 3, 2, 0)])  # sin nadie detrás, o apuntándose a sí misma
        self.assertAlmostEqual(culpable.por_memoria(solas, 16 * GB, 0).cuanto, 4)

    def test_el_calor_es_de_la_placa_o_si_no_del_procesador(self):
        a, b = foto(0, juego=[(1, 0, 1, 0)], otro=[(2, 0, 1, 0)]), foto(5, juego=[(1, 0, 1, 2)], otro=[(2, 0, 1, 20)])
        placa = culpable.por_calor({1: 90}, a, b, 8, 84, 5)
        self.assertEqual((placa.que, placa.nombre, placa.cuanto), ("placa", "Juego", 90))
        procesador = culpable.por_calor({1: 6}, a, b, 8, 84, 5)  # 20 segundos de trabajo en 5, con 8 núcleos: la mitad
        self.assertEqual((procesador.que, procesador.nombre, round(procesador.cuanto)), ("procesador", "Otro", 50))

    def test_un_programa_nuevo_con_numero_repetido_no_cuenta_lo_del_viejo(self):
        a, b = foto(0, juego=[(1, 0, 1, 0)]), foto(5, juego=[(1, 0, 1, 30)])
        b.procesos[1] = b.procesos[1]._replace(creado=2)
        self.assertEqual(culpable.trabajo(a, b, 8), {})

    def test_se_acuerda_del_juego_un_rato_despues_de_cerrarlo(self):
        d = Detective(8)
        juego, nadie = Caso("placa", "Juego", 95, True, 100, 84), Caso("procesador", "Otro", 2, False, 0, 80)
        d.visto["que-calor"] = 100
        d.anotar("que-calor", juego)
        d.anotar("que-calor", nadie._replace(cuando=130))
        self.assertEqual(d.preguntar(["que-calor"], 131), ("que-calor", juego, False))  # sigue caliente, pero ya no lo usa
        self.assertEqual(d.preguntar([], 200), ("que-calor", juego, False))
        self.assertIsNone(d.preguntar([], 400))
        d.anotar("que-calor", nadie._replace(cuando=300))
        self.assertEqual(d.casos["que-calor"].nombre, "Otro")

    def test_con_dos_problemas_cuenta_uno_por_clic(self):
        d, activas = Detective(8), ["sin-memoria", "poca-bateria"]
        for e in activas:
            d.visto[e] = 10
        self.assertEqual([d.preguntar(activas, 10 + n)[0] for n in range(4)], activas * 2)
        self.assertEqual(d.preguntar(activas, 20, "poca-bateria")[0], "poca-bateria")  # estaban actuando esa

    def test_todas_las_frases_se_pueden_decir(self):
        for quien in NOMBRES:
            for nombre in ("Juego", "el antivirus de Windows", culpable.WINDOWS, "Un programa con el nombre larguísimo de verdad"):
                for escena, que in (("sin-memoria", "memoria"), ("que-calor", "placa"), ("que-calor", "procesador"), ("poca-bateria", "procesador")):
                    for claro in (True, False):
                        for sigue in (True, False):
                            for r in frases.culpa(quien, escena, Caso(que, nombre, 41.26, claro, 0, 15.7), sigue):
                                self.assertTrue(r.strip() and "{" not in r and "None" not in r and " de el " not in r, r)
            self.assertEqual(len(frases.culpa(quien, "que-calor", None, False)), 2)
            self.assertEqual(len(frases.bien(quien, None)), 1)
        self.assertIn("6,2\u00a0GB de 16", frases.culpa("raika", "sin-memoria", Caso("memoria", "Juego", 6.24, True, 0, 15.7), True)[1])
        self.assertIn("no se cierra", frases.culpa("raika", "sin-memoria", Caso("memoria", culpable.WINDOWS, 6, True, 0, 15.7), True)[2])

    def test_se_encuentra_a_si_mismo_en_la_lista_de_windows(self):
        yo = sacar_foto().procesos[os.getpid()]
        self.assertTrue(yo.exe.lower().startswith("python") and yo.memoria > 5 << 20 and yo.trabajo > 0)
        self.assertEqual(culpable.nombrar(yo.exe.lower(), os.getpid()), "Python")


class Mouse(unittest.TestCase):
    def test_el_tiro_usa_solo_lo_ultimo_que_hizo_la_mano(self):
        a = Agarre(Cuerpo("komugi", 0, 0), (0, 0), 0)
        for n in range(1, 51):
            a.seguir((n * 10, 0), n * .01)
        self.assertAlmostEqual(a.velocidad()[0], 1000, delta=30)
        for n in range(51, 71):
            a.seguir((500, 0), n * .01)  # la mano se frenó antes de soltar
        self.assertEqual(a.velocidad(), (0, 0))

    def test_un_clic_tembloroso_sigue_siendo_un_clic(self):
        a = Agarre(Cuerpo("komugi", 0, 0), (100, 100), 0)
        a.seguir((103, 98), .01)
        self.assertFalse(a.movida)


class Escritorio(unittest.TestCase):
    def tramos(self, *adelante):
        return [(p.a, p.b) for p in borde_visible((100, 500, 1100, 900), adelante)]

    def test_una_ventana_adelante_tapa_parte_del_borde(self):
        self.assertEqual(self.tramos(), [(100, 1100)])
        self.assertEqual(self.tramos((400, 300, 700, 800)), [(100, 400), (700, 1100)])
        self.assertEqual(self.tramos((0, 0, 2000, 1000)), [])
        self.assertEqual(self.tramos((400, 600, 700, 800)), [(100, 1100)], "está más abajo del borde")
        self.assertEqual(self.tramos((400, 100, 700, 500)), [(100, 1100)], "termina justo donde empieza")
        self.assertEqual(self.tramos((150, 300, 700, 800)), [(700, 1100)], "queda un pedazo muy chico")
        self.assertEqual(self.tramos((1200, 300, 1500, 800)), [(100, 1100)], "está al costado")
        self.assertEqual(self.tramos((400, 300, 700, 800), (800, 300, 900, 800)), [(100, 400), (700, 800), (900, 1100)])

    def test_pisos_de_cada_monitor_y_saltea_las_maximizadas(self):
        m = armar([(0, 0, 2560, 1368), (2560, 200, 4480, 1240)], [(300, 700, 900, 1000), (0, 0, 2560, 1368)], 1)
        self.assertEqual(m[1:], (0, 4480, 0, 1368))
        self.assertEqual([p.y for p in m.pisos], [700, 1368, 1240])


class Dibujos(unittest.TestCase):
    def test_todos_los_cuadros_abren_y_apoyan_los_pies(self):
        for quien in NOMBRES:
            a = Album(quien)
            for modo in ("camina", "agarrada", "aire", "cae", "quieta"):
                for n in range(40):
                    cual = a.cual(modo, n / 12)
                    _, _, ancho, alto, puntos = a.abrir(cual)
                    self.assertEqual(len(puntos), ancho * alto * 4)
            for mira in (1, -1):
                (izq, arriba, ancho, alto), _, exacto = a.ubicar(a.cual("quieta", 0), 1.5, mira)
                self.assertTrue(exacto, "al 150 % se copia punto por punto")
                self.assertTrue(izq < 0 < izq + ancho and 0 <= arriba + alto <= 20, (quien, izq, arriba, ancho, alto))

    def test_las_13_escenas_abren_leyendo_de_a_poco(self):
        self.assertEqual(len(ESCENAS), 13)
        for nombre, escena in ESCENAS.items():
            a = Album(nombre, de_a_poco=True)
            for cual in a.orden[::9]:
                _, _, ancho, alto, puntos = a.abrir(cual)
                self.assertEqual(len(puntos), ancho * alto * 4)
                (izq, arriba, ancho, alto), _, _ = a.ubicar(cual, 1.5)
                fin = max(escena.lugares.values()) * UNIDAD * 1.5
                self.assertTrue(izq < 0 and izq + ancho > fin and 0 <= arriba + alto <= 25, (nombre, izq, ancho, fin, arriba + alto))
            a.cerrar()

    def test_de_cabeza_gira_alrededor_de_la_panza(self):
        a = Album("mikan")
        cual = a.cual("aire", 0)
        (_, arriba, _, alto), _, _ = a.ubicar(cual, 1.5)
        (_, arriba2, _, alto2), _, _ = a.ubicar(cual, 1.5, 1, 180)
        self.assertAlmostEqual(arriba + arriba2 + alto, -ALTO * 1.5, delta=2)
        self.assertAlmostEqual(alto, alto2, delta=2)


class Recuerdos(unittest.TestCase):
    def test_se_guardan_y_se_leen(self):
        a = Ajustes()
        a.alternar("nemu")
        a.tamaño = "Grandes"
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = os.path.join(carpeta, "a.txt")
            a.guardar(archivo)
            b = Ajustes.leer(archivo)
        self.assertEqual((b.presentes, b.tamaño), (["komugi", "raika", "mikan", "fuyu"], "Grandes"))

    def test_un_archivo_roto_no_rompe_nada(self):
        for texto in ("", "x", "tamaño=99\npersonajes=pikachu", "personajes=", "=\n=,=\0"):
            self.assertEqual(str(Ajustes(texto)), str(Ajustes()), repr(texto))

    def test_el_ultimo_no_se_puede_ir(self):
        a = Ajustes("personajes=fuyu")
        a.alternar("fuyu")
        self.assertEqual(a.presentes, ["fuyu"])


if __name__ == "__main__":
    unittest.main()
