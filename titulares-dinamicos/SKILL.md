---
name: titulares-dinamicos
description: Edita videos verticales 9:16 de una persona hablando a cámara usando solo texto, con el estilo de titulares dinámicos de tipografía mixta. Todo el texto del video va en formato titular, encadenado de principio a fin, y ese texto en movimiento es el efecto dopaminérgico: una palabra enorme, otras diminutas, sans gruesa mezclada con cursiva con serifa, líneas escalonadas que se arman palabra por palabra, y letras que pasan por detrás y por delante de la persona, cambiando de sitio en cada titular. Sin subtítulos aparte, sin tarjetas, sin cajas de color, sin emojis. Úsalo cuando pidan titulares dinámicos, solo titulares, solo textos, letras detrás de la persona, tipografía mixta, estilo editorial o subtítulos con efecto en un reel, TikTok, Short o anuncio hablado. Trae el motor en Python (PIL, numpy, ffmpeg), un instalador y una prueba.
---

# Titulares dinámicos

Convierte un video vertical de una persona hablando a cámara en una pieza donde la tipografía es la protagonista. **Todo el texto del video va en formato titular**, de principio a fin: lo que dice la persona se convierte en una cadena de titulares, uno cada 2 o 2.5 segundos, que entran palabra por palabra, cambian de sitio en cada uno y salen cuando entra el siguiente. Ese texto en movimiento es el efecto dopaminérgico del video; no hay subtítulos aparte (`CAPS = None`).

Cada titular: una palabra enorme lleva el peso, las demás son pequeñas, se mezclan una sans gruesa y una cursiva con serifa, las líneas van escalonadas y parte del texto pasa por detrás de la persona.

Las letras simples (subtítulos mínimos, `CAPS = "mini"`) quedan solo como opción si el usuario las pide expresamente.

Cada fotograma se dibuja con Python (PIL y numpy) y ffmpeg lee y escribe el video. Colores y fuentes salen de una ficha de marca, así que sirve para cualquier marca.

`KIT` es la carpeta de este skill. Cada video se trabaja en su propia carpeta, fuera del skill.

## 0. Instalación

La primera vez, corre `bash $KIT/instalar.sh`. Instala los paquetes de Python, compila en macOS la herramienta de Apple Vision que recorta a la persona (`tools/bin/seg`) y hace una prueba con un video sintético. Opciones: `--rembg` (recorte de la persona fuera de macOS), `--claude-code` (enlaza el skill en `~/.claude/skills`), `--sin-prueba`.

Sin el recorte de la persona, las letras de detrás no se dibujan y el motor lo avisa (`sin máscara de persona`). Si pasa, comprueba que existe `tools/bin/seg`: tras actualizar el skill puede venir sin compilar. Compílalo con `swiftc -O tools/seg.swift -o tools/bin/seg` (y lo mismo con `face` e `isolate`) o vuelve a correr el instalador. El motor crea solo las máscaras que falten en `masks/`, también cuando alargas una frase de `SENTS` en un proyecto ya preparado.

## 1. Marca

Mira si la marca existe en `$KIT/marcas/`. Si no, créala:

```
python3 $KIT/scripts/nueva_marca.py <carpeta> --nombre "Nombre" --acento "#C9A668" --fuente-apoyo Cursiva-Italic.ttf --fuente-ui Familia
```

Lo que define el look son dos fuentes: una sans gruesa y limpia (`fuente_ui`) y una cursiva con serifa de buen peso (`fuente_apoyo`). Sin fuentes propias usa Montserrat, que viene incluida. Pregunta solo lo que falte, en un único mensaje. Detalle en `references/marca.md`.

## 2. Flujo

**Dónde se trabaja.** Cada video tiene su carpeta de proyecto dentro del skill: `$KIT/proyectos/<nombre-del-video>/`. Ahí va todo lo que genera el skill: `conf.py`, la toma preparada (`a/`), la transcripción, las máscaras, los fotogramas de prueba y los renders intermedios. En la carpeta de videos del usuario no se crea ni se deja nada de eso: de ahí solo se lee el original, y al final solo se copia el mp4 terminado, junto al original. Todos los comandos se ejecutan dentro de la carpeta de proyecto. `proyectos/` no se publica (está en `.gitignore`).

Detalle de cada paso, variables y funciones en `references/guia.md`: léela antes del primer render.

1. **Preparar:** `python3 $KIT/scripts/preparar.py "ruta/original.mov"`. El original no se toca. Deja `a/base.mp4`, `a/voice.wav` (voz ya mejorada; la original en `a/voice_orig.wav`), `a/words.json` y `a/cortes.txt`. Lee las medidas de audio que imprime.
2. **Corregir la transcripción** con `REPL` y `FIX` en `conf.py`: cifras, nombres propios, palabras mal oídas. Lo que no se entiende con certeza se pregunta.
3. **Cortes:** `python3 $KIT/scripts/cortes.py a/voice.wav` lista los silencios reales. Con eso se escribe `SENTS`: cada frase empieza y termina en un silencio. Dos frases contiguas (el fin de una igual al inicio de la siguiente) solo valen si ese punto es una pausa: compara con `render.py plan` que ninguna palabra quede partida entre dos frases (pasó con "ganas | menos") y mide la energía de `a/voice.wav` en ventanas de 20 ms alrededor de cada corte; si hay voz (más de unos -45 dB), mueve el corte al silencio de verdad.
4. **Medir a la persona** en un fotograma del original: `ZCY` (altura del centro de la cara) y `CABEZA` (distancia del centro de la cara a la coronilla). De eso depende que las letras de detrás queden bien.
5. **Escribir los titulares de TODO el video:** cada frase de `SENTS` lleva al menos uno, y las frases largas se parten en 2 o 3, para que haya uno cada 2 o 2.5 segundos (unos 25-30 por minuto). Redacta cada uno según las reglas de la sección 3. Si una frase queda sin titular, el motor avisa.
6. **Escribir `conf.py`** a partir de `$KIT/plantillas/conf_titulares.py`. Los titulares van en la tabla `TITULARES`; no hace falta escribir tiempos, cada línea entra con la palabra hablada que se le indica.
7. **Fotogramas de prueba:** `python3 $KIT/motor/render.py plan` muestra el segundo de cada palabra y `python3 $KIT/motor/render.py test 0.5 1.6 4.2` deja fotogramas en `test/`. Saca uno de cada titular, unos 0.35 s después de que entre su última línea (antes, la línea aún está entrando; justo antes de que empiece el siguiente, ya está saliendo y se ve translúcida). Júntalos en una o dos hojas de contacto numeradas, míralos todos y muéstraselos al usuario antes del render. Mientras el usuario revisa se puede adelantar el render dentro de la carpeta de proyecto, pero nada se copia a su carpeta sin su aprobación.
8. **Render,** en segundo plano porque tarda varios minutos:
   `python3 $KIT/motor/render.py /tmp/x.mp4 && PURA=1 python3 $KIT/motor/master.py /tmp/x.mp4 <nombre>_v1.mp4`
9. **Revisar** fotogramas del video final (sección 4) y entregar solo el mp4 con número de versión: cópialo junto al video original. Las versiones del `conf.py` (`conf_v1.py`, `conf_v2.py`) se guardan en la carpeta de proyecto.

## 3. Reglas del estilo

**Que se lea siempre**
- Las letras que pasan por detrás van sobre la cabeza: la persona solo les tapa la parte baja y cada palabra se lee entera. Nunca con la cabeza tapando letras del centro.
- Lo que no puede perderse va en la línea de abajo, a la altura del pecho, que va delante.
- Cada titular necesita tiempo para leerse: si una línea entra menos de medio segundo antes de que el titular salga (porque el siguiente empieza enseguida), únelos en uno solo.
- **Márgenes seguros para redes.** Todo texto entre y=285 y y=1635, y a 90 px o más de los bordes izquierdo y derecho (`MARGEN_X`), porque las redes recortan los lados y tapan los bordes con sus botones. El motor ajusta el tamaño y la posición de cada línea para respetarlo una vez asentada (durante los 0.3 s de entrada puede cruzar el margen); compruébalo en los fotogramas de prueba. Nada sobre la cara.

**Composición del titular**
- De 2 a 4 líneas, de una a tres palabras cada una.
- Contraste de tamaños extremo: una palabra enorme y las demás pequeñas (`"s"`) o mínimas (`"xs"`). Dos líneas grandes iguales se ven planas.
- Una sola palabra clave en cursiva por titular.
- Líneas escalonadas: las pequeñas se corren a un lado y se meten en la esquina de la grande.
- Cada línea entra cuando se dice, desde un lado o desde abajo, con estela de movimiento. Por defecto las grandes alternan izquierda y derecha y las pequeñas suben desde abajo (`entrada`). El titular entero sale cuando empieza el siguiente o termina la frase.
- **El titular cambia de sitio cada vez,** como en la referencia de este estilo: sobre la cabeza, en el pecho, partido entre los dos, o en un bloque estrecho junto a la cara a la izquierda o a la derecha (solo si la persona está lejos de la cámara; si está cerca, el motor lo sube sobre la cabeza pegado a ese lado, porque la cara taparía las letras). Escribe cada titular con `lineas` y el motor rota la zona solo y nunca repite la misma dos veces seguidas, aunque fijes alguna a mano. En el pecho (zona `pecho` y la última línea de `partido`) la cursiva pasa sola a su versión de delante, porque detrás la taparía el cuerpo. Usa `zona=` solo para corregir uno que quede mal. Revisa en los fotogramas de prueba que haya al menos cuatro ubicaciones distintas.
- Todo el video va en titulares, también en videos largos: el ritmo lo da la cadena de titulares. Entre una frase y la siguiente queda una pausa breve sin texto (lo que dura el silencio); dentro de una frase, los titulares se encadenan sin huecos.
- El texto puede omitir palabras de relleno para que el titular quepa ("hasta cuánto" sin "puedes comprar"), pero nunca cambia el sentido ni añade nada.
- Minúsculas, con mayúscula solo donde toca. Las mayúsculas sostenidas rompen el estilo.

**Sonido**
- Solo algunos titulares suenan: más o menos la mitad, empezando por el primero. El motor lo reparte solo (`sonido="algunos"`).
- Nunca el mismo sonido dos veces seguidas. Rota entre dos familias, como la referencia: soplos de movimiento cuando un texto entra barriendo (`whoosh`, `air`) y tonos finos en palabras clave (`glint`, `ding`), más un golpe grave suave (`sub`).
- Un solo sonido por titular, en su palabra más grande. Con todo el video en titulares eso da un sonido cada 2.5-3 s: avisa al usuario de que lo escuche por si cansa (`SFX_G` lo baja, `sonido=False` en una fila lo quita).
- El último titular no repite el sonido del cierre (`CIERRE="cta"` suena con `sub`): fuerza otro con `sonido=`.
- Para decidir a mano: `sonido="ding"` en una fila lo fuerza y `sonido=False` la deja muda. `render.py plan` lista los sonidos que van a sonar y en qué segundo.

**Sobriedad**
- Claro y un solo acento. La cursiva va en el acento de la marca o en claro translúcido (`"kc"`).
- Sin cajas, sin emojis, sin sombras duras, sin brillos.
- Sin blanco y negro. Este estilo no lo usa nunca: la imagen va siempre a color y el énfasis lo dan el tamaño, la cursiva y el sitio del titular. El motor ignora cualquier `R.BW` del conf.

**Contenido**
- El texto sigue lo que se dice. No inventar cifras, nombres ni promesas.
- Nunca cortar una palabra ni una frase. El video arranca con la persona ya hablando.
- **La voz siempre se mejora.** `preparar.py` ejecuta `scripts/mejorar_audio.py`: mide ruido y nivel, quita retumbe y ruido de fondo según lo medido, aclara la voz, empareja frases y la deja en -16 LUFS sin recortar picos. En macOS, con ruido fuerte, prueba además el aislamiento de voz de Apple y se queda con la mejor medida. No cambia la duración ni la posición de las palabras, y el original queda en `a/voice_orig.wav`. En un proyecto ya preparado sin este paso, córrelo antes del render: `python3 $KIT/scripts/mejorar_audio.py a/voice.wav`. Dile al usuario las medidas de antes y después y que escuche el resultado; si suena metálico o hueco, `--fuerza suave`, `--aislar no` o `--restaurar`. El master final va con `PURA=1` (ganancia fija, AAC a 256 kb/s).

**Encuadre**
- El estilo luce más con la persona a media distancia o de cuerpo entero, porque la cabeza ocupa poco ancho. Con la persona cerca funciona igual, con las letras sobre la cabeza o a un lado (`lado`). Si el usuario va a grabar, recomiéndale alejarse de la cámara.

## 4. Revisión y entrega

Con fotogramas extraídos del video final:
- Cada titular se lee entero en su fotograma más cargado.
- Entre titulares no queda texto viejo encima del nuevo más allá de la transición, y no aparecen letras simples si `CAPS = None`.
- El borde del pelo no muerde letras. Si lo hace, sube el texto con `y`.
- El último cuadro: ojos abiertos y boca sin cortar.

Al entregar di: ruta y duración, qué frases llevan titular, que solo se revisaron fotogramas (movimiento, sincronía y sonido los revisa el usuario), las palabras dudosas de la transcripción y cualquier texto que no sea literal.

Este skill hace solo texto. Si piden tarjetas, gráficos, b-roll detrás de la persona, botón o portada, eso es del skill `video-maker-dopaminico`.
