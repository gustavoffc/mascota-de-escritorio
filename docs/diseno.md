# Diseño de la mascota

**Estado (24/12/2026):** los cinco viven en el escritorio, hacen las 13 escenas y reaccionan al calor, la memoria, la batería y a que no haya nadie. Al hacerles clic dicen qué programa tiene la culpa. Etapas 1 y 2 terminadas; la 3 no se empezó.

**Para qué:** una mascota que vive en la pantalla de Windows, divierte y explica en palabras simples qué le pasa a la computadora y qué programa tiene la culpa.

## Qué hace
- Camina sobre las ventanas y la barra de tareas. Se la agarra, se la lanza y rebota. Si la ventana se cierra o se mueve, se cae.
- Se infla sin RAM, transpira si la placa de video se calienta y se duerme si no hay nadie.
- Con un clic dice la causa y qué hacer.
- Se esconde con un juego en pantalla completa, sigue mirando y al volver cuenta lo que pasó.

## Etapas
1. **Mascota:** personajes, caminar, lanzar, rebotar, menú para elegir o cerrar.
2. **Siente:** RAM, placa de video, batería e inactividad, con el programa culpable.
3. **Caja negra:** registro mientras se juega, tecla para marcar una trabada y resumen al terminar.

Cada etapa se puede usar sola.

## Opciones que se consideraron
| Opción | A favor | En contra |
|---|---|---|
| **Python con ventana transparente propia (elegida)** | Anda con doble clic, sin instalar nada más | Hay que tener Python |
| Rust con ventana transparente propia | Un archivo chico, gasta poco | Windows bloquea los ejecutables propios sin firma |
| Tauri o Electron, con la vista web tal cual | Se reutiliza todo | Suma un navegador entero a la RAM que se quiere cuidar |

## Reglas
- No puede ser la culpable: meta de menos de 60 MB de RAM y menos de 1 % de procesador, medidas antes de publicar.
- Sin administrador, sin conexión a internet y sin tocar los juegos: solo lee datos de Windows y de la placa.
- La mascota solo recibe los clics que caen sobre su dibujo.
- Si no sabe la causa, lo dice.

## Personajes
Estilo chibi de anime dibujado a mano: cara achatada, ojos enormes, línea marrón irregular. Son originales, hechos con `dibujo/estilo.py` y `dibujo/elenco.py`; no copian personajes ni imágenes de terceros.

| Personaje | Manía | Carácter |
|---|---|---|
| **Komugi** | Medialunas | Alegre, saluda a todos |
| **Nemu** | Mate | Siempre con sueño |
| **Raika** | Videojuegos | Competitiva, no sabe perder |
| **Mikan** | Mandarinas | Nada le importa |
| **Fuyu** | Abrigarse | Tiene frío siempre; abraza la placa de video |

## Animaciones
Se hacen con `python dibujo/animar.py` (usa Microsoft Edge, sin abrir ventanas) y se ven en `dibujo/animaciones.html`. Cada una es una imagen con todos sus cuadros, a 12 por segundo y con fondo transparente. Esa carpeta no se sube: pesa unos 100 MB y se vuelve a generar.

| Cuándo | Escena | Quiénes |
|---|---|---|
| Muy caliente | `que-calor` | Komugi, Fuyu |
| Sin memoria | `sin-memoria` | Komugi |
| Poca batería | `poca-bateria` | Raika, Nemu |
| No hay nadie | `sin-nadie` | Los cinco |
| Terminó una partida | `lag` | Raika |
| Todo normal | `merienda`, `cabezazo` | Komugi; Nemu |
| Todo normal, juntos | `la-ola`, `torre`, `parpadeo`, `una-partida`, `un-mate`, `abrazo` | De a dos o los cinco |

Para sumar una: una función en `dibujo/escenas.py`, un renglón en `dibujo/animar.py` y otro en `programa/director.py`; después `python dibujo/animar.py nombre` y `python dibujo/empaquetar.py nombre`.

### En el escritorio
- Primero corren a juntarse en el piso más cercano donde entren todos, y recién ahí actúan en una sola ventana. Quedan parados justo donde los dibuja la escena, para que no se note el cambio.
- Si agarrás a uno, se corta la escena y te queda ese en la mano. También se corta si se cierra la ventana donde están, si se abre algo a pantalla completa o si cambiás algo del menú.
- Los límites (80 °C, 90 % de memoria, 20 % de batería, 5 minutos) están en `programa/director.py`. Hacen falta tres lecturas seguidas para reaccionar, y se apagan con margen.
- La temperatura sale del mismo lugar que usa el Administrador de tareas (`D3DKMTQueryAdapterInfo`). Comprobado: no despierta a la placa dormida y coincide con `nvidia-smi`.
- Las escenas se leen del disco cuadro por cuadro: son 94 MB en total, pero no ocupan memoria.

### El culpable
- Solo se investiga cuando algo pasó el límite, cada 5 segundos y aparte de la animación. Con todo tranquilo no se mira nada, salvo cuando le hacen clic.
- Los datos salen de listas que Windows ya tiene: `NtQuerySystemInformation` para memoria y procesador, y el contador `GPU Engine` para la placa. No se abre ningún proceso, para no molestar a los antitrampas. Comparado con Windows: 404 MB contra 404 MB, y 3,1 % contra 3,2 % de procesador.
- Se acusa a partir de: 15 % de la memoria de la compu, 25 % de la placa, 15 % del procesador por calor o 3 % por batería. Abajo de eso dicen que no hay un culpable claro.
- El calor queda un rato después de cerrar un juego, así que se acuerdan 3 minutos de quién fue.
- Las partes propias de Windows no se aconseja cerrarlas.
- Falta verlo con calor de verdad y con un juego real.

## Movimientos
Están en `dibujo/moverse.py`: 60 cuadros por personaje, siempre en el mismo orden (`TRAMOS`). Caminan hacia la derecha; para ir a la izquierda se espeja el dibujo.

| | Camina | Agarrado | Vuela | Cae |
|---|---|---|---|---|
| Komugi | Dando saltitos | Le divierte | Se le vuela el pelo | Queda mareada y se ríe |
| Nemu | Arrastra los pies | Cuelga como un trapo | Le giran el mate y el termo | Sentado, y ataja el mate |
| Raika | Canchera | Patalea furiosa | Lo disfruta | Se marea, sacude la cabeza y festeja |
| Mikan | Se bambolea | Se estira | Igual que siempre | Rebota como un flan |
| Fuyu | Pasitos cortos | Lagrimea | La frazada hace de paracaídas | La frazada le cae encima |

`dibujo/zona.js` tiene las reglas de caminar, lanzar y rebotar que usa el escritorio (`programa/cuerpo.py`). Si alguien termina de caer torcido, da un saltito más para enderezarse.

En el escritorio se usan los dibujos de `programa/dibujos/`, que arma `dibujo/empaquetar.py`: recorta lo vacío, no repite cuadros iguales y los deja comprimidos hasta el momento de mostrarlos. Los cinco pasaron de 146 MB a 10 MB sin perder calidad.

**Medido con los cinco en pantalla:** hasta 32 MB de memoria y 0,2 % del procesador, también durante las escenas y buscando al culpable (la meta era 60 MB y 1 %).

## Límites conocidos
- La temperatura del procesador no se lee de forma confiable sin administrador; la de la placa NVIDIA, sí.
- Un juego en pantalla completa exclusiva tapa todo: ahí no se ve la mascota.
