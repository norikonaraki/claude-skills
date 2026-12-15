# Modo motion

Pieza editorial: títulos cortos que se leen sin audio, listas, gráficos animados que explican cada idea, ritmo ágil sin pausas, encuadres que cambian entre tramos, subtítulos discretos, cierre con logo animado y portada.

Las reglas de estilo salieron de correcciones reales de clientes. Pesan más que el gusto propio.

## 1. Archivos

```
motion/render.py     motor: tiempos, recorte de pausas, subtítulos, títulos, listas, encuadres, cámara, blanco y negro, transiciones, velocidad, render
motion/mg.py         gráficos animados (contadores, barras, tarjetas, teléfono, línea de tiempo...)
motion/sfx.py        efectos de sonido sintetizados
comun/logo_cierre.py cierre con logo animado
scripts/preparar.py  base de video, voz, detección de cambios de toma y transcripción
scripts/portada.py   portada
```

`conf.py` se ejecuta dentro del motor, así que usa sus funciones directamente (`top`, `it`, `cue`, `countup`...) sin importar nada.

## 2. Flujo

Dentro de la carpeta del video. Los videos de más de 1.5 min tardan más de 10 minutos entre preparar y renderizar: córrelos en segundo plano.

1. **Preparar:** `python3 $KIT/scripts/preparar.py "ruta/original.mov" --modo motion`. Deja `base.mp4`, `voice.wav` (limpia y nivelada; `--voz-pura` la deja tal cual), `a.wav`, `cortes.txt` y `segmentos.txt`.
2. **Transcribir y agrupar en frases:** `segmentos.txt` trae una frase por línea lista para pegar en `SEG`. Si hay un hueco de más de 1 s sin palabras en medio de una frase, whisper se saltó texto: transcribe de nuevo ese tramo. Lo dudoso se marca para que el usuario lo confirme.
3. **Corregir:** ortografía, cifras con coma de miles y `$` solo si son dinero ("680 de puntaje", no "$680"), términos del sector, palabras clave de comentario en mayúsculas.
4. **Cambios de toma:** de `cortes.txt`, los claros y los dudosos que caen en final de frase van a `CUTS`. Los gestos de manos dan falsos positivos; ante la duda, mira los fotogramas.
5. **Final:**
   - Si el original trae una placa vieja (logo, teléfono), córtala con `NSRC`.
   - Si después de la última frase la persona se despide, mira los fotogramas. Si ya se ve que empieza a decirlo, se deja la despedida entera; una boca cortada se ve peor. Si se corta, termina en un cambio de toma 0.35 s o más después de la última palabra.
6. **Encuadre:** mide con una cuadrícula dónde están la cabeza y el mentón en 4 o 5 fotogramas y elige `ENCUADRES`, `ENC_ANCLA` y la altura de lo de abajo (sección 5).
7. **Plan de bloques:** por tramo, qué se dice, qué título lleva, qué animación y qué tramos van solo con subtítulos. Elige si hay blanco y negro (regla 19), el close up y las 2 transiciones.
8. **`conf.py`** a partir de `$KIT/plantillas/conf_motion.py`.
   - Un comentario `#` en medio de una línea anula todo lo que sigue en esa línea. Los comentarios van al final o en su propia línea.
9. **Fotogramas de prueba:** `python3 $KIT/motion/render.py test 6.5 13.6 27.5` genera `t_<segundo>.jpg` en segundos del original. Míralos todos en una hoja de contacto. Si falta un título o entra tarde, revisa el `cue`: puede estar tomando otra aparición de la palabra.
10. **Render:** `python3 $KIT/motion/render.py salida_v1.mp4` (unos 3 minutos por minuto de video). Un "Broken pipe" del lector al final es normal: el motor deja de leer en `NSRC`. Borra `mezcla.wav` al terminar.
11. **Revisión fotograma a fotograma** (sección 9), **portada** (sección 8) y entrega.

## 3. `conf.py`

```python
MARCA="demo"
SRC="base.mp4"; VOICE="voice.wav"; ASR_WAV="a.wav"
NSRC=2101                      # último fotograma útil del original
CUTS=[117,265,447]             # fotogramas donde el original cambia de toma
NUM={"3":1,"taxes":2}          # sílabas habladas de cifras, siglas y palabras en otro idioma
SEG=[(0.18,3.75,"Texto corregido de la frase."), ...]   # una frase por segmento, cortar en las pausas
PAUSA=0.12; PAUSA_MARGEN=(0.04,0.06); VEL=1.08          # ritmo ágil
CAM=[(57.27,70.03,"push",1.05)]                         # de corte a corte, con moderación
BN=[(3.90,8.83)]; BOOM_GAIN=0.4                         # remate de alerta, termina en cambio de toma; o BN=[]
ZT=[26.50,38.50]; ZT_N=3                                # dos transiciones en cambios de sección
ENCUADRES=[1.08,1.28,1.03,1.18,1.30,1.05,1.22,1.12]; ENC_MIN=60; XF=0
CIERRE="logo"                                           # None para terminar sin logo
YL=1100                                                 # altura de la etiqueta de lista
def build():
    ...
```

Otras opciones: `ENC_ANCLA` (0 deja los encuadres anclados arriba), `TOP_A` y `BOT_A` (fuerza de los degradados, 0.62 y 0.55; 0 los apaga), `BP0` (dónde empieza el de abajo), `REM` (tramos de fotogramas a quitar a mano si no se usa `PAUSA`).

Todos los tiempos van en segundos del original. `cue("palabra", despues_de)` devuelve el inicio de esa palabra según el reparto por sílabas dentro de la frase (no los tiempos de whisper): pon `despues_de` holgado y compruébalo en los fotogramas de prueba.

## 4. Estilo

### Texto

1. **Título arriba, centrado:** etiqueta pequeña en color de acento con una línea corta, título en la fuente de título (mayúsculas, color claro; cifras clave y remates en acento) y como mucho una línea de apoyo debajo. `top()` y `sub()`.
2. **Escrito para leerse sin audio.** Los textos acompañan lo que se dice pero no lo copian: cada título y cada elemento de lista se entiende solo ("De noche, escucha el barrio", no "De noche / escucha"). Separar partes con coma y un espacio.
3. **Resumir.** Título de 2 a 4 palabras. Lo normal es etiqueta y una línea, o una o dos líneas sin etiqueta. La línea de apoyo solo si suma algo que el título no dice. Si un bloque pide más de tres líneas, sobra texto.
4. **Las muletillas no son título.** "Otra cosa", "por cierto", "además", "mira" no van como etiqueta ni como título.
5. **Listas** abajo a la izquierda, con ícono o marca; cada elemento entra cuando se nombra.
   - Solo con 3 elementos o más. Con 1 o 2 cosas el tramo va con subtítulos o, si es importante, con título y línea de apoyo.
   - Si un título ya presenta la lista, la lista va sin etiqueta propia.
   - Si la etiqueta abre una frase ("SI…"), cada elemento la completa con su verbo.
   - Las etiquetas que la persona no dice se avisan al entregar.
6. **Subtítulos solo cuando no hay texto en pantalla.** El motor los apaga durante títulos, listas y gráficos. Cuida los restos: si al terminar un bloque queda una palabra suelta de subtítulo o repite lo ya escrito, ocúltala con `nocap.append((t0, t1))`. Ninguna frase hablada se queda sin mostrar de una forma u otra.
   - Título, lista y subtítulo nunca se pisan: el motor mantiene los subtítulos apagados hasta que el bloque termina de desvanecerse. Con piezas sueltas (`els.append(El(...))`, `bpan.append`) añade tú el `nocap` hasta `t1+0.35`.
7. **Zona segura:** todo texto entre y=285 y y=1635. Los títulos empiezan en y=300.

### Imagen

8. **Degradado negro fijo arriba y de abajo hacia arriba**, todo el video. No entra ni sale con cada bloque. Sin desenfoque. Si detrás de los títulos hay carteles o cuadros con letras, `TOP_A=0.92`.
9. **Gráficos animados que expliquen** cada cifra o idea clave (sección 6), **solo si aportan:** si el título ya lo dice todo ("CERRAMOS EN 3 SEMANAS"), no se suma un gráfico que repite la cifra.
10. **Abajo, a la altura del pecho, nunca del cuello o la boca.** Listas y gráficos se colocan según la distancia de la persona (sección 5) y se revisan en el plano más cerrado de `ENCUADRES`.
11. **Tramos sin gráficos:** dejar respirar algunos, solo con subtítulos.

### Ritmo

12. **Ágil por defecto.**
    - `PAUSA=0.12; PAUSA_MARGEN=(0.04,0.06)`: recorta por energía todo silencio de 0.12 s o más, también dentro de las frases y al inicio.
    - `VEL=1.08`: acelera la parte hablada sin cambiar el tono; el logo queda a velocidad normal. 1.12 se sintió demasiado rápido; no pasar de 1.15.
    - El motor nunca recorta el último silencio antes del final: la última palabra termina entera.
13. **Cortes secos** (`XF=0`). La disolvencia ablanda los cambios de encuadre.

### Cámara

14. **Encuadre distinto entre tramos.** `ENCUADRES=[1.08,1.28,1.03,1.18,1.30,1.05,1.22,1.12]` alterna planos más cerca y más lejos en los cortes. Es lo que da dinamismo.
15. **Zoom con moderación.** Topes:

    | Duración | Close up o acercamiento (`CAM`) | Transiciones de zoom (`ZT`) | `ENC_MIN` |
    |---|---|---|---|
    | 1 min | 1 o 2 | 2 | 60 (un cambio cada 2 s como mucho) |
    | 2 a 3 min | 1 | 2 | 150 (cada 5 s) |

    El blanco y negro ya lleva su close up: no sumarle otro movimiento al lado.
16. **Close up siempre de corte a corte.** `CAM=[(inicio, fin, "punch"|"push", zoom)]` con inicio y fin en cortes reales (el motor ajusta si hay uno a menos de 0.3 s). `"punch"` 1.10 en un remate sin gráficos; `"push"` 1.05 en el cierre.
17. **Transición de zoom con desenfoque** (`ZT`, `ZT_N=3`): 3 fotogramas antes del corte la imagen se acerca y se desenfoca. Solo en cambios de sección, sin sonido, nunca en el corte que entra o sale del blanco y negro.
18. **Nada se desvanece sobre la escena siguiente.** Títulos, listas y gráficos que preceden a una transición o al blanco y negro terminan unos 0.5 s antes del corte.

### Blanco y negro

19. **Uno como máximo, y solo si encaja.**
    - **Solo en un remate negativo o de alerta:** un error común, un riesgo. En un mensaje positivo se ve dramático; ahí no se usa. Mejor un video sin blanco y negro que uno donde no encaja.
    - **Termina en un cambio de toma real** (un fotograma de `CUTS`). Vuelve a color con corte seco, sin fundido ni sonido.
    - **Entrada:** destello blanco de 4 fotogramas y golpe grave bajo (`BOOM_GAIN=0.4`).
    - **Texto en dos jerarquías que golpeen:** título corto y abajo el remate.
    - **La animación anterior cierra sola** antes del destello (por ejemplo `pingpong(..., tstop=...)`).
    - Nunca al final ni sobre una lista o animación.

### Sonido

20. **Solo en momentos clave**, nunca en transiciones. El motor deja pasar `pop`, `hit`, `roll`, `thud` y `boom`.
    - **Cifra que sube:** `roll`, un clic seco por cada salto, siempre con el mismo tono; `thud`, golpe grave suave, al llegar. `countup` y `cards2` ya lo incluyen.

## 5. Encuadre

- **Arriba** (y 300 a 520): etiqueta, línea, título y como mucho una línea de apoyo. La cabeza tiene que quedar debajo en todos los encuadres.
- **Subtítulos:** centrados en y≈1470.
- **Según la distancia de la persona** (medida en el original):

| Persona | `ENCUADRES` | Etiqueta de lista `YL` | Gráficos centrados |
|---|---|---|---|
| Media (cabeza en y≈480 a 500) | 1.03 a 1.30, ancla por defecto | 1100 | y≈1250 |
| Muy cerca (mentón en y≈1000) | 1.03 a 1.30 | 1180 | y≈1330 a 1370, tercio inferior en 1300 |
| Lejos o sentada (cabeza en y≈400 a 450) | 1.18 a 1.32, `ENC_ANCLA=0` | 1180 | y≈1220 a 1370; preferir títulos de una línea |

## 6. Piezas del motor

Texto (`render.py`):
- `top(etiqueta, [(linea, t, color)], t0, t1, size, y)`: bloque superior; devuelve la y siguiente. `sub(y, t, t1, texto, color, size)`: línea de apoyo.
- `titulo(principal, apoyo, t0, t1)`: dos jerarquías, principal en acento y apoyo en la fuente de apoyo.
- `bhead(etiqueta, y, t0, t1)` e `it(y, t, t1, texto, mark=...)`: lista. Marcas: `dot`, `check`, `x`, `i:<icono>`. Texto con partes: `[("Con lluvia,",1),(" mira dónde corre el agua",0)]` (1 es negrita).
- `third(t0, t1, y)`: isotipo con nombre y rol de la marca, para cuando la persona se presenta.
- `els.append(El(imagen, x, y, t0, t1))` con `obox("TEXTO", w, h)`, `label("TEXTO")` o `icon(nombre, tamaño)` para piezas sueltas.

Animaciones (`mg.py`). Los textos son parámetros:

| Idea en el guion | Función |
|---|---|
| Una cifra | `countup(t0, t1, y, valor, pre="$", step=100)` |
| Dos cantidades | `cards2(t0, t1, (titulo, valor, pie, t), (...))` |
| Un porcentaje | `grid100(t0, t1, tg1, tg2, etiqueta=, n1=, n2=)` |
| Algo que se completa o no alcanza | `fillbar(..., l1=, l2=, l3=)`, `fullbar(..., l1=, l2=)` |
| Antes y después | `cashbars(t0, t1, td, l1=, l2=, k=)` |
| Una trayectoria | `timeline(t0, t1, [(arriba, abajo, t)])`, todos los puntos con texto |
| Aportes periódicos | `savebars(t0, t1, tc, etiqueta="MES")` |
| Documentos o revisión | `statement(t0, t1, titulo=)` |
| Falta de coordinación | `pingpong(t0, t1, ta, tb, tc, tstop=, izq=, der=, bola=)` |
| Reparto de tareas | `duo(t0, t1, tl, tr1, tr2, izq=, der=, pie=, filas=)` |
| Opciones que se parecen | `clones(t0, t1, tlab, etiqueta=)` |
| Llamadas sin respuesta | `phone(t0, t1, head=, row=)` |
| Llamado a la acción | `bounce` (flecha), `pulse` con `icon("chat")` |
| Imagen de apoyo real | `foto(ruta, t0, t1, modo="tarjeta"|"completa")` |
| Fondo para un gráfico | `fondo(t0, t1, x0, y0, x1, y1)` |

`weeks` (calendario) y `steps` existen pero suelen sentirse de más: úsalos solo si aportan algo que el título no dice.

Íconos (`icon(nombre, tamaño)`): house, doc, columns, search, tag, shield, percent, lock, pin, list, chat, med, down, plus.

**Animación nueva:** una función que añada `Dyn(fn, t0, t1, dout)`, donde `fn(capa, draw, tl)` dibuja en el tiempo `tl` desde la entrada. Registra el tramo en `bpan` (y en `nocap` si no lleva título) y, si es un momento clave, un sonido con `fx(t, "pop")`. Prueba el diseño en una imagen suelta antes de montarlo: un ícono que no se entiende se corrige ahí.

## 7. Plan de cámara

- Primero los cortes reales (`CUTS`): de ellos dependen el blanco y negro, el close up y las transiciones.
- `ENCUADRES` da el dinamismo de fondo. Encima, como mucho lo que dice la tabla de la regla 15.
- **Close up (`punch`)** en un remate o pregunta sin gráficos, de corte a corte. **Acercamiento (`push`)** en el cierre.
- **Transiciones (`ZT`):** el tiempo de inicio de la frase que abre una sección; el motor lo lleva al corte más cercano. Comprueba que ese corte no es el del blanco y negro.
- No repetir el mismo recurso en dos cortes seguidos.

## 8. Portada

`python3 $KIT/scripts/portada.py <marca> <fotograma.png> "LÍNEA 1" "LÍNEA 2" <zoom> <centro_x> salida.jpg [desenfoque]`

- Fotograma con sonrisa abierta y manos a la vista; suelen estar en el primer medio segundo o al final. Sácalo del original.
- Foto natural, dos líneas de pocas palabras arriba, nada más. Sin píldoras, bloques ni fondos ajenos.
- Texto: 2 a 4 palabras que funcionen como gancho; lo mejor es la frase con la que abre el video o una pregunta directa.
- `zoom` deja la cabeza justo debajo del texto. El desenfoque (7) solo si el fondo tiene letreros; necesita `rembg`.
- Presenta dos opciones de texto y recomienda una.

## 9. Revisión

Con fotogramas extraídos del video final, no solo los de prueba:
- Una hoja de contacto con un fotograma de cada bloque: nada fuera de la zona segura, nada sobre la cara o la boca, ningún título faltante, textos completos.
- Fotograma a fotograma, la entrada y la salida del blanco y negro y de cada transición: el destello cae en el primer fotograma, nada del bloque anterior se cruza con el siguiente, el color vuelve de golpe.
- Ningún subtítulo suelto de una palabra ni que repita un título.
- Ninguna lista de menos de 3 elementos, ningún punto o caja vacía, ninguna muletilla como título.
- El final: la última palabra completa (mira el nivel del audio en los últimos segundos), la boca sin cortar, el logo completo.
- Cuenta los movimientos de cámara y transiciones contra la tabla de la regla 15.

## 10. Cómo funciona el motor por dentro

Útil para depurar o extenderlo.

- **Tiempos:** los bloques se escriben en segundos del original; `M(t)` convierte a tiempo de salida restando los tramos quitados.
- **Pausas:** energía en ventanas de 20 ms del audio a 16 kHz; silencio es más de 28 dB bajo el percentil 95 (`PAUSA_DB`).
- **Tiempo por palabra:** dentro de cada segmento se reparte por sílabas (cifras y siglas con sus sílabas habladas en `NUM`) y la puntuación se ancla a las pausas reales.
- **Elementos:** `El` (imagen fija con entrada y salida suaves) y `Dyn` (dibujo por fotograma).
- **Subtítulos:** trozos de 2 a 4 palabras; un trozo se oculta si empieza dentro de un tramo de `nocap`.
- **Encuadres:** zoom por tramo entre cortes según `ENCUADRES`, ignorando cortes a menos de `ENC_MIN` fotogramas del último cambio; tope 1.32.
- **Transición:** zoom hasta 1.20 con desenfoque gaussiano creciente en los `ZT_N` fotogramas previos al corte.
- **Blanco y negro:** escala de grises con algo más de contraste, zoom 1.12, destello de 4 fotogramas, regreso a color con corte seco en el cambio de toma.
- **Audio:** tramos de voz unidos con fundidos de 12 ms; efectos por debajo de la voz; sin música.
- **Velocidad:** tras el render, `setpts` y `atempo` sobre la parte hablada, y el logo se concatena sin tocar.
- **Render:** `libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart`, AAC 192k.
