# Mascota de escritorio

**Cinco personajes que viven en tu pantalla y te dicen por qué anda mal la compu.** Caminan por el borde de las ventanas, los podés agarrar y lanzar, y cuando algo se llena o se calienta actúan lo que pasa. Les hacés clic y nombran al programa que tiene la culpa.

*English: five original chibi characters that live on your Windows desktop. They walk on your windows, you can throw them around, and they act out what is going on with your PC: heat, full memory, low battery. Click one and it names the program to blame. Pure Python standard library, no dependencies, no internet, no admin rights.*

![Los cinco haciendo la ola](docs/la-ola.png)

## Cómo se usa
Hace falta Windows y [Python](https://www.python.org/downloads/). No hay que instalar nada más. Probado en Windows 11 con Python 3.12.

1. Botón verde **Code** → **Download ZIP**, y descomprimilo. Son unos 100 MB: casi todo son dibujos.
2. Doble clic en `mascota.pyw`.
3. Arrastralos y soltalos para lanzarlos. Con un clic saltan y te cuentan cómo está la compu.
4. Con clic derecho sobre cualquiera, o en el ícono al lado del reloj, elegís quiénes están, el tamaño, qué escena querés ver (**Que actúen**) o **Cerrar**.

Si cerrás o movés la ventana donde están parados, se caen. Con un juego o un video a pantalla completa se esconden solos.

## Quién tiene la culpa
Haceles clic cuando algo anda mal, o hasta 3 minutos después:

![Raika culpa a un programa por la memoria y Mikan a otro por el calor](docs/culpable.png)

| Problema | Te dicen |
|---|---|
| Memoria llena | El programa que más usa y cuántos GB, sumando todas sus partes (Chrome tiene muchas) |
| Calor | El que más exige la placa de video o, si ninguno la usa, el procesador |
| Poca batería | El que más hace trabajar al procesador |

Si no hay un culpable claro, lo dicen en vez de acusar a cualquiera. Con dos problemas a la vez, cada clic cuenta uno. Si está todo bien, te dicen cuál usa más memoria. Para que se callen: otro clic, o clic en el globo.

## Cuándo hacen cada cosa
| Pasa esto | Hacen esto |
|---|---|
| La placa de video llega a 80 °C | Komugi se derrite y Fuyu, por fin, está feliz |
| Memoria al 90 % o más | Komugi come de más y se infla |
| Batería al 20 % o menos, sin enchufar | Raika se queda sin pila |
| Nadie toca la compu por 5 minutos | Duermen los cinco bajo la misma frazada, hasta que volvés |
| Cerrás algo que estuvo 5 minutos o más a pantalla completa | Raika sale diciendo que fue el lag |
| Todo tranquilo, cada 2 o 3 minutos | Una de otras ocho: mate, partida, abrazo, la ola… |

Mientras la compu siga mal, repiten la escena cada 2 o 3 minutos. Si sacás a alguno, no se hacen las escenas donde actúa.

<details>
<summary>Ver las 13 escenas</summary>

![Un momento de cada escena](docs/momentos.png)
</details>

<details>
<summary>Ver cómo camina, cuelga, vuela y cae cada uno</summary>

![Los cinco caminando, agarrados, volando y cayendo](docs/movimientos.png)
</details>

## Los personajes
| | Manía | Carácter |
|---|---|---|
| **Komugi** | Medialunas | Alegre, saluda a todos |
| **Nemu** | Mate | Siempre con sueño |
| **Raika** | Videojuegos | Competitiva, no sabe perder |
| **Mikan** | Mandarinas | Nada le importa |
| **Fuyu** | Abrigarse | Siempre con frío: abraza la placa de video |

Son originales y no hay ninguna imagen de terceros: están dibujados con código, cuadro por cuadro.

## Cuánto gasta
Con los cinco en pantalla: hasta 32 MB de memoria y 0,2 % del procesador (medido en un i9-13980HX). Con la pantalla apagada no dibuja nada, y preguntar la temperatura no despierta a la placa de video.

No usa internet, no manda datos a ningún lado y no pide permisos de administrador. Tampoco toca otros programas: solo mira dónde están las ventanas y lo que Windows informa de la compu y de cada programa.

## Lo que todavía no sabe
- La temperatura que mira es la de la placa de video. La del procesador no se lee bien sin permisos de administrador.
- Las reacciones se probaron simulando el calor, la memoria llena y la batería baja. Falta verlas con un juego real y con dos monitores.

## Cómo está hecha
Python sin librerías: habla directo con Windows por `ctypes`.

| Archivo | Qué hace |
|---|---|
| `programa/cuerpo.py` | Caminar, volar y rebotar. No sabe nada de Windows |
| `programa/escritorio.py` | Encuentra los bordes de las ventanas donde pararse |
| `programa/sentidos.py` | Lee temperatura, memoria, batería y hace cuánto que nadie toca nada |
| `programa/director.py` | Decide qué escena toca y dónde se hace |
| `programa/procesos.py` | Cuánta memoria, procesador y placa usa cada programa |
| `programa/culpable.py` | Decide quién tiene la culpa, y si alcanza para acusarlo |
| `programa/frases.py` | Cómo lo dice cada personaje |
| `programa/globo.py` | Dibuja el globo donde hablan |
| `programa/ventana.py` | Las ventanas transparentes, el ícono y el menú |
| `programa/dibujos.py` | Los cuadros, comprimidos |
| `programa/principal.py` | Junta todo |
| `dibujo/` | El código que dibuja a los personajes y las escenas |

Para probar las reglas: `python pruebas.py`. Para cambiar un dibujo: `python dibujo/animar.py` y después `python dibujo/empaquetar.py`. El porqué de cada decisión está en [docs/diseno.md](docs/diseno.md).

## Licencia
[MIT](LICENSE), también para los dibujos.
