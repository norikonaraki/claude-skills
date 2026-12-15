# Guía de titulares dinámicos

## 1. Archivos

| Archivo | Qué hace |
|---|---|
| `motor/render.py` | Monta las frases, compone cada fotograma y lo manda a ffmpeg |
| `motor/kit.py` | `kit.titulares(R, TITULARES)` arma todos los titulares desde la tabla. `K.frase_capas` es la pieza que dibuja cada uno |
| `motor/caps.py` | Letras simples opcionales (`CAPS="mini"`); por defecto no se usan |
| `motor/cierre.py` | Cierres opcionales: logo animado o llamado a la acción |
| `motor/master.py` | Volumen final y música opcional |
| `motor/fx.py`, `gfx.py`, `ui.py`, `sfx.py` | Texto, curvas de animación y sonidos sintetizados |
| `tools/bin/seg` | Recorte de la persona con Apple Vision (macOS). Fuera de macOS se usa `rembg` |
| `scripts/` | `preparar.py`, `cortes.py`, `nueva_marca.py`, `agregar_cierre.py`, `prueba.py` |

## 2. `conf.py`

| Variable | Por defecto | Qué hace |
|---|---|---|
| `MARCA` | `"demo"` | Carpeta de la ficha de marca |
| `TAKES` | obligatorio | `{"a": dict(base=..., voice=..., asr=..., words=..., zoom=1.0)}` |
| `SENTS` | obligatorio | Una tupla `(toma, inicio, fin, zoom)` por frase, en segundos del original |
| `ZCY` | `{}` (900) | Altura del centro de la cara por toma |
| `CABEZA` | 195 | Px del centro de la cara a la coronilla con zoom 1 |
| `YCAP` | 1130 | Altura de las letras simples (solo con `CAPS="mini"`; 1310 queda a la altura del pecho) |
| `CAPS` | `"mini"` en el motor, `None` en la plantilla | `None`: todo el texto va en titulares (modo por defecto del skill). `"mini"` solo si el usuario pide subtítulos |
| `CIERRE` | `None` | `"logo"`, `"cta"` o `None` |
| `WSHIFT` | 0.0 | Segundos que se retrasan las palabras de whisper |
| `FIX`, `REPL` | `{}` | Correcciones de la transcripción: frase entera o palabra suelta |
| `XFADE` | 0.0 | Disolvencia entre frases. Cortes secos por defecto |
| `SFX_G` | 1.0 | Volumen de los sonidos. 0 los apaga |
| `SFX_AIRE` | `True` | Permite el soplo corto cuando entra un titular desde un lado |
| `MARGEN_X` | 90 | Margen lateral seguro en px. Ningún titular queda más cerca del borde |
| `MARGEN_Y` | 285 | Margen superior seguro en px. Si las líneas sobre la cabeza no caben, se achican juntas |
| `MEDIA_CABEZA` | 170 | Medio ancho de la cabeza con pelo, en px con zoom 1. Decide si cabe un bloque junto a la cara. Mídelo en un fotograma de prueba |

### Cómo medir `ZCY` y `CABEZA`

Saca un fotograma de `a/base.mp4` y anota la y del centro de la cara (entre los ojos y la boca) y la y de la coronilla. `ZCY` es la primera; `CABEZA` es la resta. Con esos dos valores el motor pone las letras de detrás sobre la cabeza en cualquier zoom.

## 3. La tabla `TITULARES`

```python
TITULARES = [
    dict(frase=0, lineas=[("Solo", "s", "solo", -0.7), ("3 de cada 10", "k", "tres"), ("personas", "b", "personas")], hasta="que"),
    dict(frase=0, lineas=[("que empiezan", "s", "que"), ("lo logran", "b", "lo")]),
    dict(frase=2, lineas=[("y casi", "xs", "y"), ("nadie", "b", "nadie"), ("te lo dice", "kc", "te")], zona="lado_der", sonido="ding"),
]
def build(R):
    kit.titulares(R, TITULARES)
```

Cada fila es un titular. **Todas las frases de `SENTS` llevan al menos uno** (con `CAPS=None` el motor avisa de las que no), y una frase larga se parte en 2 o 3 filas seguidas con la misma `frase`: cada una sale sola cuando entra la siguiente, así que no hace falta `hasta`.

- `frase`: índice de la frase en `SENTS`.
- `lineas`: las líneas de arriba hacia abajo. El motor elige en qué zona de la pantalla va el titular y la cambia en cada uno.
- `zona`: para fijarla a mano. La rotación automática nunca pone dos titulares seguidos en el mismo sitio, también cuando alguno va fijado.

  | Zona | Dónde queda |
  |---|---|
  | `"partido"` | Las primeras líneas sobre la cabeza, detrás de la persona, y la última en el pecho, delante |
  | `"arriba"` | Todo sobre la cabeza, detrás |
  | `"pecho"` | Todo en el pecho, delante. La cursiva pasa sola a su versión de delante |
  | `"lado_izq"`, `"lado_der"` | Bloque estrecho a la altura de la cara, pegado a un borde, detrás de la persona. Solo cabe cuando la persona está lejos de la cámara. Si entre la cabeza y el margen quedan menos de 300 px, el motor pone el titular sobre la cabeza pegado a ese lado |

- `arriba` y `abajo`: en lugar de `lineas`, para decidir a mano qué va sobre la cabeza y qué en el pecho.
- `hasta`: palabra hablada donde termina el titular. Sin ella dura hasta el siguiente titular de la misma frase o hasta el final de la frase.
- `lado`: 0 centrado, -1 alineado al borde izquierdo, 1 al derecho. Sin indicarlo rota solo.
- `sonido`: `"whoosh"`, `"air"`, `"glint"`, `"ding"`, `"sub"`, `"pop"` o `"tick"` para forzar un sonido en este titular; `False` para dejarlo mudo. Sin indicarlo decide el motor: suena más o menos la mitad y con sonidos distintos.
- Otras opciones: `oscurecer` (0 a 1: cuánto se apaga el fondo detrás de la persona; 0.45 por defecto), `entrada` (por dónde entran las líneas: `"auto"`, `"lados"`, `"izq"`, `"der"`, `"abajo"` o `"enfoque"`), `ancho` (ancho máximo de las líneas), `y` e `y2` (alturas a mano).

Cada línea es `(texto, estilo, palabra_hablada, corrimiento)`:

- `texto`: lo que se lee. Puede resumir varias palabras habladas.
- `palabra_hablada`: la palabra que la hace entrar. Se busca en orden dentro de la frase, por el inicio de la palabra y en minúsculas. `None` la hace entrar al empezar la frase. Si la misma palabra sale dos veces, las líneas anteriores ya avanzaron el punto de búsqueda.
- `corrimiento`: opcional, de -1 a 1. Corre la línea a la izquierda o a la derecha para escalonar.

### Estilos

| Estilo | Qué es | Dónde va |
|---|---|---|
| `"xs"` | Mínima | Una palabra de enlace en la esquina de una grande |
| `"s"` | Pequeña | Palabras de enlace |
| `"b"` | Grande y gruesa, en claro | La idea. Arriba va detrás de la persona; abajo, delante |
| `"k"` | Cursiva con serifa, enorme, en acento, detrás | Palabra clave, arriba |
| `"kc"` | Igual, en claro translúcido | Versión más sobria de la clave |
| `"kf"` | Cursiva en acento, delante | Palabra clave en el pecho |

Para cambiar un tamaño o un color en un video: `dict(..., estilos={"b": ("S-Black", 190, None, False)})`. Los valores son fuente, tamaño, color (`None` claro, `"acento"`) y si va detrás.

### Qué titular poner

| Momento | Composición que funciona |
|---|---|
| Gancho | Dos o tres titulares seguidos, cada uno distinto. Clave en cursiva arriba, idea gruesa abajo |
| Cifra o dato | La cifra en `"k"` o `"b"`, lo demás en `"xs"` |
| Remate o alerta | Una gruesa arriba y la clave en `"kf"` abajo |
| Presentación | Pequeña y el nombre en `"k"`, solo arriba |
| Llamado a la acción | Solo abajo, con `oscurecer=0`: clave en `"kf"` y el verbo en `"b"` |

Las frases que explican algo largo se parten en varios titulares de 2 o 3 líneas, uno por idea: por ejemplo "Tienes tu compañía / desde hace más de / *2 años*", luego "facturas más de / **$100,000** / *al año*", luego "y tienes más de / **680** / *de credit score*".

| Momento | Composición que funciona |
|---|---|
| Enumeración o pasos | Un titular por paso, con el verbo en `"b"` ("reviso", "negocio", "revisar") y el objeto en cursiva |
| Frase de enlace corta ("Hacemos la oferta") | Dos líneas: pequeña y clave en cursiva |

**Ritmo:** uno cada 2 o 2.5 s. Si una línea entra menos de medio segundo antes de que el titular salga, une ese titular con el siguiente.

## 4. Dentro de `build(R)`

Además de `kit.titulares`:

- `R.PUNCH.append((R.cue("palabra", desde), fin, 1.08))`: zoom de golpe desde una palabra.
- `R.fx(t, "sub")`: un sonido suelto. `kit.titulares(R, TITULARES, sonido="algunos")` ya reparte los sonidos; `sonido="todos"` pone uno en cada titular y `sonido=False` ninguno. `ubicacion="fija"` desactiva la rotación de ubicaciones.
- `R.NOCAP.append((a, b))`: apaga las letras simples en un tramo (solo con `CAPS="mini"`).
- `R.cue("palabra", despues_de)`: segundo de salida de una palabra. `R.sent_range(i)`: inicio y fin de la frase.

Para un titular hecho a mano: `K = kit.Kit(R); K.frase_capas(t0, t1, arriba=[(texto, estilo, t, corrimiento)], abajo=[...])`, con tiempos en segundos de salida.

## 5. Comandos

```
python3 $KIT/motor/render.py plan                 frases, tiempos y cada palabra con su segundo
python3 $KIT/motor/render.py test 0.5 1.6 4.2     fotogramas en test/ (segundos de salida)
python3 $KIT/motor/render.py /tmp/x.mp4           render
PURA=1 python3 $KIT/motor/master.py /tmp/x.mp4 salida_v1.mp4      volumen final con ganancia fija (la voz ya viene mejorada)
MUS=tema.mp3 PURA=1 python3 $KIT/motor/master.py ...              con música bajo la voz
CONF=conf_b python3 $KIT/motor/render.py ...      otra configuración de la misma carpeta
python3 $KIT/scripts/agregar_cierre.py video.mp4 salida.mp4 --marca <marca> --cierre logo
```

Al terminar borra `/tmp/x.mp4`, `mix.wav`, `mix_musica.wav` y `voz_mont.wav`. La carpeta `masks/` guarda el recorte de la persona de cada fotograma y se puede reutilizar entre versiones.

## 6. Problemas conocidos

- **Una línea de detrás desaparece a mitad del titular:** falta la máscara de esos fotogramas (pasa al alargar una frase de `SENTS` en un proyecto ya preparado). Comprueba que existe `tools/bin/seg`; si no, compílalo (`swiftc -O tools/seg.swift -o tools/bin/seg`) y el motor creará las máscaras que falten.
- **Una cursiva en el pecho no se ve:** va detrás y el cuerpo la tapa. En `pecho` y en la última línea de `partido` el motor ya la pasa a `"kf"`; si la pusiste con `arriba`/`abajo` a mano, usa `"kf"`.
- **Una línea se ve translúcida en el fotograma de prueba:** el titular ya está saliendo. Saca el fotograma unos 0.35 s después de que entre la última línea.

- **Las letras de detrás no aparecen:** falta el recorte de la persona. Corre `instalar.sh`.
- **La cabeza tapa letras:** `ZCY` o `CABEZA` están mal medidos, o la frase tiene otro zoom. Mide de nuevo o sube el texto con `y`.
- **Una palabra corta detrás no se lee:** pásala a `abajo`, o usa una clave más larga.
- **La cursiva se pierde sobre el fondo:** sube `oscurecer` a 0.6 o usa una cursiva de más peso en la marca.
- **`cue` no encuentra la palabra:** mira `render.py plan`; puede estar escrita distinto (cifras, tildes) o caer en otra frase.
- **Una línea entra tarde o temprano:** ajusta `WSHIFT`; whisper suele ir de 0.2 a 0.3 s adelantado.
- **Palabra que suena cortada:** el corte de `SENTS` cayó fuera de un silencio. Remide con `cortes.py`.

## Audio

La voz se mejora siempre, al preparar el video, con `scripts/mejorar_audio.py`:

```
python3 $KIT/scripts/mejorar_audio.py a/voice.wav                  mide, limpia y deja la mejor versión en a/voice.wav
python3 $KIT/scripts/mejorar_audio.py a/voice.wav --fuerza suave   menos reducción de ruido (suave, media, fuerte)
python3 $KIT/scripts/mejorar_audio.py a/voice.wav --aislar no      sin aislamiento de voz de Apple
python3 $KIT/scripts/mejorar_audio.py a/voice.wav --restaurar      vuelve a la voz original
```

Imprime, antes y después: ruido de fondo, nivel de voz, voz sobre ruido, LUFS y pico. Siempre parte de `a/voice_orig.wav`, así que se puede repetir con otra fuerza sin acumular procesos. No cambia la duración ni mueve las palabras: corrige el retraso que mete el filtro de ruido. Las medidas no sustituyen al oído: el usuario tiene que escuchar el resultado.
