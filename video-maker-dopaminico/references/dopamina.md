# Modo dopamina

Anuncio o reel de alto estímulo: tarjetas claras tipo app que se animan, titulares grandes, subtítulos en mayúsculas con la palabra activa en una caja del color de acento, b-roll detrás de la persona, zooms de golpe y pantalla final con llamado a la acción.

Las reglas de estilo salieron de correcciones de clientes sobre anuncios reales. Cada punto pasó por al menos una versión rechazada.

## 1. Archivos

| Archivo | Qué hace |
|---|---|
| `dopamina/render.py` | Monta las frases, compone cada fotograma y lo manda a ffmpeg. Arma `mix.wav` (voz y efectos). |
| `dopamina/kit.py` | Atajos para `build(R)`: `K.titular`, `K.card`, `K.bgv`, `K.button`, `K.whip`, `K.glitter`. |
| `dopamina/ui.py` | Tarjetas, textos `T()` (oscuro, para tarjetas) y `TS()` (sobre video, con sombra) y animaciones `place()`, `blur_in()`, `slide_reveal()`, `spring()`, `expo()`. |
| `dopamina/caps.py` | Subtítulos estilo anuncio (`CAPS="caja"`). |
| `dopamina/cierre.py` | Pantallas finales: `cta` y `logo`. |
| `dopamina/fx.py`, `gfx.py` | Fuentes (`font("S-Black", 60)` es la sans de la marca; `font("Serif", 76)` la de apoyo), `text_img`, `paste_c`, fotos, curvas. |
| `dopamina/sfx.py` | Efectos de sonido sintetizados. |
| `dopamina/dop.py` | Clips de b-roll y overlays en modo screen. |
| `dopamina/master.py` | Paso final: música opcional y volumen. |
| `tools/bin/seg` | Máscara de la persona con Apple Vision (macOS). Fuera de macOS se usa `rembg` si está instalado. |
| `tools/bin/isolate`, `tools/match_eq.py` | Aislamiento de voz e igualación de espectro. `mejorar_audio.py` usa el aislamiento cuando hay ruido fuerte; la igualación sirve para unir tomas grabadas en lugares distintos. |

## 2. Flujo

Todo se ejecuta dentro de la carpeta del video.

1. **Preparar:** `python3 $KIT/scripts/preparar.py original.mov --modo dopamina`. Crea `a/base.mp4`, `a/voice.wav` (voz mejorada con `mejorar_audio.py`; la original queda en `a/voice_orig.wav`), `a/a.wav`, `a/words.json` y `a/cortes.txt`. Para una segunda toma: `--toma b`.
2. **Corregir** `a/words.json` con `REPL` (palabras sueltas) y `FIX` (frase completa) en `conf.py`. No edites el json a mano.
3. **Cortes:** `python3 $KIT/scripts/cortes.py a/voice.wav` lista cada silencio real con el corte sugerido. Con eso se escribe `SENTS`: cada frase empieza y termina en un silencio. Compara un par de palabras de `words.json` con esos silencios para medir `WSHIFT` (whisper suele ir unos 0.2 a 0.3 s adelantado).
4. **Plan por frase** siguiendo la jerarquía de la sección 4.
5. **`conf.py`** a partir de `$KIT/plantillas/conf_dopamina.py`.
6. `python3 $KIT/dopamina/render.py plan` imprime clips, tiempos de salida de cada frase y cada palabra con su segundo. Sirve para ubicar los `cue`.
7. `python3 $KIT/dopamina/render.py test 3.2 10.5 18.9` deja fotogramas en `test/` (segundos de salida).
8. **Render y master**, en segundo plano:
   ```
   python3 $KIT/dopamina/render.py /tmp/x.mp4 && PURA=1 python3 $KIT/dopamina/master.py /tmp/x.mp4 reel_<nombre>_v1.mp4
   ```
   - `PURA=1`: solo ganancia fija a la voz (hasta −15 LUFS o pico −1 dBFS, lo que llegue primero). Sin `PURA` se aplica un limitador.
   - Con música: añade `MUS=ruta/tema.mp3`. Ajustes: `MLVL=-15` (dB respecto a la voz), `MDUCK=6` (cuánto baja mientras se habla), `MOFF=0` (segundo de inicio).
   - Borra `/tmp/x.mp4` y los wav intermedios (`mix.wav`, `mix_musica.wav`, `voz_mont.wav`) al terminar.
9. **Revisar** sobre el video final: fotogramas en cada corte con cambio de zoom, entrada y salida del blanco y negro, último cuadro antes del cierre. Volumen con `ffmpeg -i video -af ebur128 -f null -`.

`CONF=conf_b python3 $KIT/dopamina/render.py ...` usa otra configuración de la misma carpeta.

## 3. `conf.py`

### Ajustes generales

| Variable | Por defecto | Qué hace |
|---|---|---|
| `MARCA` | `"demo"` | Carpeta de la ficha de marca |
| `TAKES` | obligatorio | Tomas: `{"a": dict(base=..., voice=..., asr=..., words=..., zoom=1.0)}` |
| `SENTS` | obligatorio | Una tupla `(toma, inicio, fin, zoom)` por frase, en segundos del original. El zoom es fijo de corte a corte |
| `ZCY` | `{}` (900) | Altura de la cara por toma: centro del zoom |
| `CABEZA` | 195 | Distancia en px del centro de la cara a la coronilla con zoom 1. La usan los textos que van detrás de la persona |
| `YCAP`, `YCAP_BW` | 1310 | Altura de los subtítulos, normal y en blanco y negro |
| `CAPS` | `"caja"` | `"caja"` (anuncio), `"mini"` (editorial: mínimos y en claro), `"simple"` o `None`. `conf.draw_caps(cv, t, ycap, R)` reemplaza el dibujo |
| `CIERRE` | `"cta"` | `"cta"`, `"logo"` o `None`. `conf.endcard(tl, last)` reemplaza la pantalla |
| `TAIL` | según el cierre | Duración de la pantalla final (3.2 s cta, 4.0 s logo) |
| `WSHIFT` | 0.0 | Segundos que se retrasan las palabras de whisper |
| `FIX`, `REPL` | `{}` | Correcciones de la transcripción |
| `PAUSA` | 99 | Pausa mínima que se recorta dentro de una frase. 99 no recorta: las pausas se quitan solo entre frases |
| `MARGEN` | (0.08, 0.12) | Aire antes y después de cada tramo recortado |
| `XFADE` | 0.2 | Disolvencia entre frases. El motor la omite sola si cambia el zoom o el blanco y negro |
| `VOZ_PURA` | `True` | La voz va tal cual. Con `False` se nivela y comprime |
| `SFX_G` | 1.0 | Volumen de los efectos |
| `HL` | `[]` | Palabras resaltadas en los subtítulos `"simple"` |

### Dentro de `build(R)`

- `s, e = R.sent_range(i)`: segundo de salida en que empieza y termina la frase `i`.
- `R.cue("palabra", despues_de)`: segundo de salida de esa palabra (compara por inicio, sin signos). Así cada elemento entra cuando se dice.
- `R.add(fn, t0, t1, dout=0.45, layer=3)`: registra un elemento. `fn(cv, tl, a)` dibuja en el lienzo RGBA; `tl` es el tiempo local. La salida suave la pone el motor. Capas 5 o más van encima de los subtítulos.
- `R.NOCAP.append((a, b))`: oculta los subtítulos en ese tramo.
- `R.PUNCH.append((a, b, 1.08))`: zoom de golpe desde una palabra hasta el final de la frase.
- `R.BW.append((s, e))`: blanco y negro en una frase completa.
- `R.fx(t, "tick")`: efecto de sonido. Suaves: `tick`, `tap`, `sub`, `glint`, `chime`, `pop`, `thud`. `trans` solo en transiciones.
- `R.behind(fn, t0, t1)`: dibujo detrás de la persona (necesita máscara).
- `R.POST.append(fn)`: `fn(img, t)` procesa el fotograma final (así funciona `K.whip`).

### Atajos (`K = kit.Kit(R)`)

- `K.titular("Arriba", "GRANDE", t0, t_grande, t1)`: titular de dos líneas, la grande en acento. Apaga los subtítulos.
- `K.titular_capas("GRANDE", "Línea pequeña", t0, t1)`: titular con profundidad. El texto grande pasa por detrás de la persona y la línea pequeña va por delante. Opciones: `al_frente=t` (el texto grande salta de detrás hacia delante en ese segundo), `cruza=1` o `-1` (entra deslizándose por detrás desde un lado), `size`, `y_f`, `t_delante`, `color`. Necesita máscara.
- `K.frase_capas(t0, t1, arriba=[...], abajo=[...])`: la frase hablada convertida en titular de tipografía mixta con profundidad. Cada línea es `(texto, estilo, t_entrada)`. Estilos: `"s"` pequeña sans, `"b"` grande gruesa, `"k"` palabra clave en la cursiva de la marca, enorme, en acento y detrás de la persona, `"kc"` igual en claro, `"kf"` clave delante. `arriba` queda sobre la cabeza, detrás de la persona, y `abajo` en el pecho, delante. `oscurecer=0.45` apaga el fondo detrás de la persona para que se lea. Sustituye a los subtítulos del tramo. Necesita máscara.
- `K.frase_bloque(t0, t1, [(texto, estilo, t), ...])`: variante para palabras largas: la frase como un solo bloque compacto alrededor de la cara. Las líneas grandes ocupan casi todo el ancho y se montan unas sobre otras; las que quedan a la altura de la cabeza pasan por detrás y las que quedan bajo el mentón van por delante. El motor decide la capa por la altura. Estilos: `"b"` gruesa, `"s"` pequeña, `"k"` cursiva en acento, `"kc"` cursiva en claro. Opciones: `yc`, `corte`, `ancho`, `oscurecer`. Necesita máscara.
- `K.card(lambda tl: ui.req_card(tl, rows), t0, t1, y=1420)`: tarjeta con entrada de resorte. Apaga los subtítulos.
- `K.bgv("video/broll/clip.mp4", seg_inicial, t0, t1, focus=0.45)`: b-roll detrás de la persona.
- `K.button(t0, t_clic, t1, label=None)`: botón que late y cursor que hace clic. El texto por defecto es `boton` de la marca.
- `K.whip(t)`: barrido con desenfoque de movimiento y su sonido.
- `kit.two(cv, a, t, img_arriba, img_grande, t0, tb, t1, y)`: lo mismo que `titular` para usar dentro de un `fn` propio.

### Tarjetas de `ui.py`

| Función | Uso |
|---|---|
| `req_card(tl, rows, titulo=)` | Lista cuyas filas se encienden con check cuando se nombran. `rows = [(texto, t_on)]` |
| `checklist(rows, tl)` | Filas con interruptor que se enciende |
| `stats_card(tl, items)` | Nombre de la marca y dos datos: `[(t_on, "18", "años", "De experiencia"), ...]` |
| `profile(tl, chips)` | Perfil con isotipo y hasta dos chips `[(t, texto)]` |
| `limit_card(tl, t_bar, titulo=, sub=, marca=, frac=)` | Barra que se llena hasta un tope y lo marca |
| `options_card(tl, t_fit, titulo=, encaja=)` | Tres opciones: las que no encajan se apagan |
| `bank_card(tl, t_in, titulo=, rows=, pie=)` | Movimientos que entran; las entradas se marcan en verde |
| `call_card(tl, t_chk, etiqueta=, titulo=, fila=)` | Videollamada con el isotipo |
| `compare(p, a=, b=)` | Antes y después con manija que barre |
| `skyline(tl, alt, titulo=)` | Barras que crecen en ola |
| `rent_months(tl, titulo=)` | Doce meses que se marcan |
| `progress_ring(frac, pct_txt, label)` | Anillo de progreso |
| `people_row(tl, lit, n=10)` | "1 de cada n" con siluetas |
| `notification(app, title, body, icon=)` | Notificación tipo teléfono (`house`, `x`, `check`) |
| `search_bar(txt, caret)` | Barra de búsqueda |
| `glow_button(txt, glow, pressed)`, `cursor()` | Botón y cursor |
| `vslider`, `toggle`, `ticker`, `glow_ring` | Piezas sueltas |

Todas devuelven una imagen que se coloca con `ui.place(cv, img, x, y, tl, a=a)` o `paste_c`. Los textos son parámetros; los valores por defecto son neutros o salen de la ficha de marca.

**Tarjeta nueva:** una función que parte de `ui.card(w, h)`, dibuja a 2x con `ui.hi()` y `ui.lo()`, escribe con `ui.T()` y `gfx.blit_left()`, y anima con `ui.spring()` según `tl`. Deja 50 px de relleno entre el texto y el borde. Prueba el diseño en una imagen suelta antes de montarlo en el video.

## 4. Estilo

### Voz y audio
- **La voz siempre se mejora, una sola vez y al preparar:** `scripts/mejorar_audio.py` limpia ruido, aclara y nivela sin mover las palabras, y guarda el original en `a/voice_orig.wav`. En el render no se vuelve a procesar: `VOZ_PURA=True` y master con `PURA=1` (ganancia fija), para no acumular compresores ni limitadores. Tampoco se filtra en el blanco y negro.
- **Música** solo si la piden. Tranquila, sin golpes, unos 15 dB bajo la voz y 6 dB menos mientras se habla.
- **Efectos:** los sintetizados son suaves. Nunca más de 2 en unos 0.3 s (el motor ya los filtra) y ninguno tapa el inicio de una palabra. El "shhh" (`trans`) va solo en transiciones, nunca cuando entra un texto.

### Cortes
- **Nunca cortar una palabra ni una frase.** Los cortes se miden con `cortes.py`, no a ojo ni con whisper.
- El video empieza con la persona ya hablando, no con el gesto previo.
- **Disolvencia** de 0.2 s solo entre planos con el mismo encuadre. Disolver dos zooms distintos da doble imagen.
- **Zoom:** un solo cambio a la vez. Close up de 1.06 a 1.12 de corte a corte, o un `PUNCH` de 1.08 desde una palabra clave hasta el final de la frase. Sin punch dentro de una escena que ya tiene close up ni justo antes de un corte a otro zoom.
- **Blanco y negro:** una frase corta de remate, una vez por video, con close up de 1.12. Sin destello ni golpe y sin tocar la voz.

### Qué va en pantalla
- **Jerarquía:** primero los elementos (tarjetas, botones, gráficos), después los subtítulos, por último los titulares.
- **Titular y subtítulo nunca chocan.** Mientras hay un titular, una tarjeta o un botón, los subtítulos de ese tramo van apagados, y siguen apagados medio segundo más, hasta que el elemento termina de salir. Los atajos de `kit` lo hacen solos. Si se dejan los subtítulos encendidos a propósito (`nocap=False`), `kit` sube cualquier línea que caiga sobre la franja de subtítulos (`YCAP`) y lo avisa. Con elementos propios hechos con `R.add`, agrega tú el `R.NOCAP` hasta `t1 + 0.5` y compruébalo en un fotograma de prueba justo al final del elemento.
- **Una sola cosa a la vez.** Cada frase completa se cubre con un solo recurso. No se alternan subtítulo, titular y subtítulo cada 2 o 3 palabras.
- **Gancho:** sin subtítulos desde el primer fotograma; bastan los titulares, que dicen lo mismo que la persona y quedan en pantalla hasta que termina de decirlo.
- **Subtítulos:** en mayúsculas, palabra activa en la caja de acento, todas sobre una línea base común. Un desalineado se nota mucho.
- **Textos fieles:** lo que se lee sigue lo que se dice. Primera letra en mayúscula en titulares, botones y textos de interfaz.
- **Cifras:** entran completas. Sin contadores que suben desde 0 en este modo.
- **Rechazo y aprobación:** X roja para un rechazo, check verde o del color de acento para una aprobación.
- **Sin huecos largos:** no dejar 5 s o más sin ningún elemento en los momentos importantes.
- **Márgenes:** el texto nunca va pegado al borde de su caja.

### Elementos animados
- Entrada con impulso: resorte con sobrepaso moderado, desenfoque que se aclara o barrido. Los fundidos solos se ven formales.
- Salida suave de 0.45 s (fundido, se encoge un 4 % y baja 24 px), siempre antes del corte. La pone el motor; el elemento debe terminar unos 0.3 s antes (`e - 0.3`).

### Estilo editorial: todo el texto en titulares
Es lo que el usuario pide como "solo titulares". Sale de estudiar reels de creadoras que usan la tipografía como protagonista. Todo el texto del video va en formato titular, de principio a fin: lo que dice la persona se convierte en una cadena de titulares, uno cada 2 o 2.5 segundos (unos 25 a 30 por minuto), que entran palabra por palabra, cambian de sitio y salen cuando entra el siguiente. No hay subtítulos aparte: `CAPS = None`. Sin tarjetas, sin botón y sin blanco y negro.

Cómo se arma:
- **`kit.titulares(R, TITULARES)`** arma todos los titulares desde una tabla sin escribir tiempos. Cada fila es `dict(frase=i, lineas=[(texto, estilo, palabra_hablada, corrimiento)], hasta="palabra")`. El motor elige la zona de la pantalla y la cambia en cada titular (partido entre cabeza y pecho, sobre la cabeza, en el pecho, o junto a la cara si la persona está lejos), nunca dos seguidos en el mismo sitio. `zona=` fija la de una fila.
- **Cada frase de `SENTS` lleva al menos un titular** y las frases largas se parten en 2 o 3, uno por idea. Si una frase queda sin titular, el motor avisa. Si un titular saldría antes de medio segundo de entrar su última línea, únelo con el siguiente.
- El texto puede omitir palabras de relleno para caber, pero nunca cambia el sentido ni añade nada.
- **Márgenes seguros:** ningún texto asentado queda a menos de 90 px de los bordes laterales (`MARGEN_X`) ni por encima de y=285 (`MARGEN_Y`).
- **Sonido:** suena más o menos la mitad de los titulares, con un sonido distinto cada vez (`whoosh`, `glint`, `air`, `ding`, `sub`). Con todo el video en titulares eso da uno cada 2.5 a 3 s: avisa al usuario de que lo escuche por si cansa (`SFX_G` lo baja, `sonido=False` en una fila lo quita, `sonido="ding"` lo fuerza).
- **Fotogramas de prueba:** saca cada uno cuando el titular ya está asentado (0.4 s después de su última línea y antes de que salga), no mientras entra.
- Las letras simples (`CAPS="mini"`, de una a tres palabras, pequeñas, a la altura del pecho) quedan solo como opción si el usuario pide subtítulos entre titulares.

Reglas de cada titular:
- **Contraste de tamaños extremo.** Una palabra enorme lleva el peso y las demás son pequeñas o mínimas (`"s"`, `"xs"`). Dos líneas grandes del mismo tamaño se ven planas.
- **Dos fuentes:** sans gruesa en claro y cursiva con serifa para la palabra clave. La cursiva va en el acento de la marca o en claro translúcido (`"kc"`), que es más sobrio. En el pecho la cursiva pasa sola delante de la persona.
- **Líneas escalonadas.** No todo centrado: las palabras pequeñas se meten en la esquina de la grande con el cuarto valor de la línea (`("que", "xs", "que", 0.8)` la corre a la derecha).
- **Se arma palabra por palabra,** cada línea cuando se dice, entrando desde un lado o desde abajo con estela de movimiento (`entrada="auto"`; también `"lados"`, `"izq"`, `"der"`, `"abajo"`, `"enfoque"`).
- **Sin sombras duras ni colores vivos.** Claro y un solo acento. Minúsculas, con mayúscula solo donde toca.
- **Encuadre.** Este estilo luce más con la persona a media distancia o de cuerpo entero, porque la cabeza ocupa poco ancho. Con la persona cerca, las letras de detrás van sobre la cabeza (lo hace `frase_capas`) o a un lado.

### Frases con tipografía mixta y profundidad (`K.frase_capas`)
Es el estilo de los reels donde el texto es protagonista: no hay subtítulos aparte, la frase misma se arma en pantalla. Es la opción por defecto para letras detrás y delante de la persona.
- **Que se lea siempre.** Las líneas de detrás van sobre la cabeza: la persona solo les tapa la parte baja y cada palabra se lee entera. Un texto que rodea la cara con la cabeza tapando letras del centro se vuelve incomprensible; ya se probó y se rechazó.
- `frase_capas` calcula esa altura sola con `ZCY` (centro de la cara), `CABEZA` (distancia del centro de la cara a la coronilla con zoom 1, 195 px por defecto) y el zoom de la frase. Mide `ZCY` y `CABEZA` en un fotograma del original antes de empezar; si la persona está más cerca o más lejos, cambia `CABEZA` en `conf.py`.
- Parte cada frase en golpes de 1 a 2 segundos. Cada golpe lleva de 2 a 4 líneas: una pequeña con las palabras de enlace, y una palabra clave en cursiva o una gruesa. Arriba van detrás de la persona; abajo, a la altura del pecho, van delante.
- Cada línea entra cuando se dice (`R.cue`) y el golpe entero sale cuando empieza el siguiente. Sin huecos entre golpes dentro de la misma frase.
- Minúsculas con mayúscula solo donde toca. Las mayúsculas sostenidas rompen este estilo.
- Fondo claro o cargado: deja `oscurecer` entre 0.35 y 0.6. Fondo oscuro o desenfocado: 0.
- Cuando en el mismo golpe hay b-roll detrás de la persona, las líneas de arriba pierden contraste contra el video: pon la idea en la línea de abajo o sube `oscurecer`.
- Puede cubrir el video entero o mezclarse con tarjetas, b-roll, zoom y botón. En un mismo tramo va texto o tarjeta, nunca los dos, y nunca junto con los subtítulos de caja.
- Revisa en los fotogramas de prueba un golpe de cada zoom distinto: la altura cambia con el zoom.

### Frase en bloque alrededor de la cara (`K.frase_bloque`)
- Líneas gigantes apiladas alrededor de la cara: las que caen a la altura de la cabeza pasan por detrás y las de bajo el mentón van por delante.
- La cabeza tapa el centro de las líneas de detrás. Solo funciona con palabras largas ("requ…itos" se entiende); con cortas se pierde la palabra ("re…so"). El motor avisa cuando una línea corta cae a la altura de la cara.
- Úsalo solo si el usuario lo pide y con encuadres donde la cabeza ocupa poco ancho. En cualquier otro caso, `frase_capas`.

### Titulares con letras detrás y delante de la persona
- El texto grande va sobre la coronilla para que la cabeza tape solo su parte baja y se lea entero. Por defecto `y` se calcula con `ZCY`, `CABEZA` y el zoom; ajústalo mirando los fotogramas de prueba. La línea pequeña va delante, a la altura del pecho (`y_f=1240`). Si queda entero por encima de la cabeza no se nota el efecto; si la cara tapa más de un tercio, no se lee.
- Una palabra o dos, muy grandes. La frase completa se entiende sumando la línea pequeña de delante.
- Uno o dos por video, en el gancho o en un remate. Repetido pierde fuerza.
- `al_frente` trae las letras delante de la persona y a esa altura le tapan la frente. Úsalo solo como golpe corto al final del titular (medio segundo), o deja el texto siempre detrás.
- Revisa el borde del pelo en los fotogramas de prueba: con pelo suelto o fondo parecido a la ropa la máscara puede morder letras. Si pasa, sube o baja el texto.
- Necesita máscara. Sin ella el motor avisa y no dibuja el texto de detrás: usa `K.titular` normal.

### B-roll detrás de la persona
- Entra con un fundido de 0.6 s y sale en 0.55 s, encuadrado con `focus` para que se vea lo importante.
- Necesita máscara. Sin `tools/bin/seg` ni `rembg`, el motor avisa y no lo dibuja: usa una tarjeta en su lugar.
- Las máscaras se guardan en `masks/` con el tiempo de origen en el nombre; no hace falta borrarlas si cambian los cortes.

### Cierre de anuncios
- `CIERRE="cta"`: pantalla oscura de 3.2 s que entra fundiendo desde el último cuadro, con las tres líneas `cta_1`, `cta_2`, `cta_3` de la marca, tres chevrones en cascada y un golpe grave suave.
- En la última frase va el botón con el cursor (`K.button`), que hace clic cuando se dice la acción.
- `CIERRE="logo"` para contenido que no es anuncio.

## 5. Trampas conocidas

- **Palabra que suena cortada:** el error está en los tiempos de whisper. Remide con `cortes.py`.
- **"Doble zoom raro":** sale de disolver dos zooms distintos o de encadenar cambios de zoom.
- **Elemento cortado de golpe:** terminaba justo en el corte. Que termine 0.3 s antes.
- **`cue` no encuentra la palabra:** mira la lista de `render.py plan`; puede estar escrita distinto o caer en otra frase. `cue` compara el inicio de la palabra en minúsculas.
- **Parpadeo al final:** extrae cuadros cada 0.1 s del final del original y termina la última frase con los ojos abiertos.
- **Comparar antes y después de un corte:** `ffmpeg -ss T -i video -frames:v 1 f.jpg` sobre el render final.
