---
name: video-maker-dopaminico
description: Edita videos verticales 9:16 de una persona hablando a cámara (reels, TikToks, Shorts, anuncios, series) con estilo dopamínico para cualquier marca. Entrega el mp4 con cortes limpios sin pausas, subtítulos palabra a palabra, tarjetas tipo app animadas, titulares con letras detrás y delante de la persona, listas y gráficos animados, b-roll detrás de la persona, encuadres que cambian, blanco y negro de remate, efectos de sonido, cierre con llamado a la acción o logo animado, y portada. Úsalo cuando pidan hacer, editar, rehacer o corregir un reel, video vertical o anuncio hablado, crear la ficha de una marca para video, agregar el cierre a un video ya hecho o hacer la portada, aunque no digan "dopamínico". Trae dos motores en Python (PIL, numpy, ffmpeg), un instalador y una prueba.
---

# Video Maker Dopamínico

Convierte un video vertical de una persona hablando a cámara en una pieza editada con ritmo ágil y estímulos visuales constantes. Cada fotograma se dibuja con Python (PIL y numpy) y ffmpeg lee y escribe el video. La línea gráfica vive en una ficha de marca, así que el mismo método sirve para cualquier marca.

`KIT` es la carpeta de este skill. Cada video se trabaja en su propia carpeta, fuera del skill, y los motores se ejecutan desde ahí sin copiarlos.

## 0. Instalación

La primera vez, corre `bash $KIT/instalar.sh`. Instala los paquetes de Python, compila en macOS las herramientas de Apple Vision (`tools/bin/seg` para la máscara de persona, `face` e `isolate`) y edita un video sintético en los dos modos para confirmar que todo funciona. Opciones: `--rembg` (máscara de persona fuera de macOS y portadas con fondo desenfocado), `--claude-code` (enlaza el skill en `~/.claude/skills`), `--sin-prueba`.

Si algo falla más adelante por un paquete o una herramienta que falta, vuelve a correr el instalador antes de buscar otra salida. `python3 $KIT/scripts/prueba.py` repite solo la prueba.

## 1. Elegir el modo

El skill trae dos motores. Elige uno por video según lo que pida el usuario. Si no lo dice, propón el que encaje y confirma con fotogramas de prueba.

| | Modo dopamina | Modo motion |
|---|---|---|
| Se ve como | Anuncio de alto estímulo: tarjetas claras tipo app, titulares grandes, subtítulos en mayúsculas con la palabra activa en una caja de color | Contenido editorial: título arriba, listas, gráficos animados sobre el video, subtítulos discretos |
| Recursos propios | Tarjetas (`ui.py`), frases de tipografía mixta con letras por detrás y por delante de la persona (`K.frase_capas`), b-roll detrás de la persona con máscara, botón con cursor, pantalla final de llamado a la acción, música con ducking | Encuadres que cambian entre tramos, transición de zoom con desenfoque, blanco y negro con destello, contadores, líneas de tiempo, logo animado, aceleración de la voz, portada |
| Cortes | Por frase, medidos con la voz real; varias tomas | Recorte automático de todo silencio; una toma |
| Ideal para | Anuncios (Meta, TikTok), ganchos fuertes, videos de 30 a 90 s | Series, contenido educativo, videos de 1 a 3 min |
| Guía completa | `references/dopamina.md` | `references/motion.md` |

### Cómo pide el usuario cada estilo

Dentro del modo dopamina hay tres estilos. Estas palabras del usuario los eligen sin más explicación:

| El usuario dice | Qué se hace |
|---|---|
| "solo titulares", "solo textos", "titulares dinámicos", "estilo editorial", "como los reels de tipografía" | **Editorial.** Todo el texto del video va en titulares con efecto encadenados, uno cada 2 o 2.5 segundos, que cambian de sitio en cada uno (`kit.titulares` con una tabla; `CAPS = None`). Cada frase lleva al menos un titular. Sin subtítulos aparte, sin tarjetas, sin botón y sin blanco y negro. Subtítulos mínimos (`CAPS="mini"`) solo si el usuario los pide. Detalle en `references/dopamina.md`, sección "Estilo editorial". |
| "mixto", "titulares y elementos", "con elementos dopamínicos" | **Mixto.** Titulares con efecto en el gancho y las frases clave, subtítulos mínimos (`CAPS="mini"`) en el resto, y además tarjetas, b-roll detrás, zoom de golpe y botón en los tramos que explican algo. En un mismo tramo va texto o tarjeta, nunca los dos. |
| "anuncio dopamínico", "con tarjetas", o no dice nada sobre el texto | **Anuncio.** Tarjetas tipo app, titulares de dos líneas y subtítulos de caja (`CAPS="caja"`). |

Si pide "titulares" sin más, es el editorial. La guía del modo dopamina explica cómo se arma cada uno.

Lee la guía del modo elegido antes del primer render. Las reglas de estilo que traen salieron de correcciones reales de clientes y pesan más que el gusto propio. Si el usuario pide algo distinto, manda el usuario.

## 2. Ficha de marca

Cada marca es una carpeta en `$KIT/marcas/<marca>/` con `marca.py`, sus fuentes y su logo. Los dos modos leen la misma ficha. Detalle de cada campo en `references/marca.md`.

1. Mira si la marca ya existe en `$KIT/marcas/`. `demo` es una marca de ejemplo.
2. Si no existe, reúne: nombre y rol de la persona o marca, usuario de redes, color de acento, isotipo y logo apilado para fondo oscuro (PNG transparentes) y, si las tiene, sus tipografías. Busca primero en lo que el usuario ya dio y pregunta solo lo que falte, en un único mensaje.
3. Créala:
   ```
   python3 $KIT/scripts/nueva_marca.py <carpeta> --nombre "Nombre" --rol "Rol" --usuario @cuenta --acento "#C9A668" \
       --isotipo iso.png --logo logo_apilado.png --fuente-titulo Titulo.ttf --fuente-texto Texto.ttf
   ```
   Sin logo genera uno provisional con la inicial; avísalo y pide el real antes de la entrega final. Sin fuentes usa Montserrat, que viene incluida.
4. Verifica que las fuentes tengan tildes, signos de apertura, cifras y símbolos de moneda, y ajusta `marca.py` a mano si hace falta.

## 3. Flujo de trabajo (los dos modos)

Los pasos concretos, los nombres de variables y las funciones están en la guía de cada modo. El orden es el mismo:

1. **Preparar.** Dentro de la carpeta del video:
   `python3 $KIT/scripts/preparar.py "ruta/original.mov" --modo dopamina` o `--modo motion`. El original no se toca. Deja la base a 1080x1920 y 30 fps, la voz, la transcripción y los cambios de toma detectados.
2. **Corregir la transcripción:** cifras, nombres propios, términos del sector y palabras que whisper oye mal. Lo que no se entiende con certeza se pregunta.
3. **Medir los cortes con la voz real,** no con los tiempos de whisper (suelen ir adelantados). `python3 $KIT/scripts/cortes.py a/voice.wav` lista los silencios reales.
4. **Plan por frase o por tramo:** qué lleva cada uno (tarjeta, titular, lista, gráfico, b-roll, blanco y negro, close up o solo subtítulos). Cada texto se redacta para entenderse con el video en silencio.
5. **Escribir `conf.py`** en la carpeta del video partiendo de `$KIT/plantillas/conf_dopamina.py` o `conf_motion.py`, con `MARCA="<marca>"`.
6. **Fotogramas de prueba** de cada bloque con `render.py test ...`. Míralos todos antes del render completo. Ante un cambio de planteamiento, muéstraselos al usuario primero.
7. **Render** en segundo plano, porque tarda varios minutos (unos 3 minutos por minuto de video):
   - Dopamina: `python3 $KIT/dopamina/render.py /tmp/x.mp4 && PURA=1 python3 $KIT/dopamina/master.py /tmp/x.mp4 reel_<nombre>_v1.mp4`
   - Motion: `python3 $KIT/motion/render.py <nombre>_v1.mp4`
8. **Revisar el video final** con fotogramas extraídos de él: cada corte con cambio de zoom, entrada y salida del blanco y negro, último cuadro antes del cierre (ojos abiertos, boca sin cortar), nada sobre la cara, nada fuera de la zona segura. Mide el volumen con `ffmpeg -af ebur128`.
9. **Portada** si va al feed: `python3 $KIT/scripts/portada.py <marca> <fotograma.png> "LÍNEA 1" "LÍNEA 2" <zoom> <centro_x> portada.jpg`. Presenta dos opciones de texto.
10. **Entregar** solo el mp4 final con número de versión (`_v1`, `_v2`), sin intermedios en la carpeta.

Para agregar solo la pantalla final a un video ya renderizado: `python3 $KIT/scripts/agregar_cierre.py <video> <salida> --marca <marca> --cierre cta|logo`.

## 4. Reglas que valen para los dos modos

**Contenido**
- No inventar. Nada de testimonios, cifras, teléfonos, textos legales ni nombres que no estén en el audio o confirmados por el usuario. Los gráficos no sugieren datos que nadie dijo; si una proporción es ilustrativa, se avisa.
- Lo que hay en pantalla es lo que se está diciendo. Si no hay imagen que coincida exactamente, se hace una tarjeta o un gráfico en vez de usar un clip que diga otra cosa.
- El original no se toca. Se trabaja sobre copias.

**Cortes y voz**
- **La voz siempre se mejora.** En modo dopamina, `preparar.py` ejecuta `scripts/mejorar_audio.py`: mide ruido y nivel, quita retumbe y ruido de fondo según lo medido, aclara la voz, empareja frases y la deja en -16 LUFS sin recortar picos; en macOS, con ruido fuerte, prueba además el aislamiento de voz de Apple. No cambia la duración ni la posición de las palabras y el original queda en `a/voice_orig.wav`. En un proyecto ya preparado sin este paso: `python3 $KIT/scripts/mejorar_audio.py a/voice.wav` antes del render. En modo motion la limpieza ya va dentro de `preparar.py`. Dile al usuario las medidas de antes y después y que escuche el resultado; si suena metálico o hueco, `--fuerza suave`, `--aislar no` o `--restaurar`.
- Nunca cortar una palabra ni una frase. El video arranca con la persona ya hablando y la última palabra termina entera.
- El final no cae en un parpadeo ni con la boca a medio abrir: revisa el último cuadro.

**Pantalla**
- Una sola cosa a la vez. Los subtítulos se apagan mientras hay un título, una lista, una tarjeta o un gráfico que cubre esa frase, y nunca repiten un texto que ya está escrito.
- Las letras que pasan por detrás de la persona se tienen que leer enteras: van sobre la cabeza, que solo les tapa la parte baja. Nunca con la cabeza tapando letras del centro.
- Titular y subtítulo nunca chocan, ni en el espacio ni en el tiempo: los subtítulos siguen apagados hasta que el titular o la tarjeta termina de salir. Revisa un fotograma de prueba justo al final de cada titular.
- Zona segura: todo texto entre y=285 y y=1635 (lienzo de 1080x1920). Nada sobre la cara ni la boca; lo de abajo va a la altura del pecho.
- Los elementos entran con impulso y salen suaves, y terminan unos 0.3 a 0.5 s antes del corte siguiente. Nada se corta de golpe ni se desvanece sobre la escena siguiente.
- Dejar respirar algunos tramos solo con subtítulos, sin pasar de 5 s sin ningún estímulo en los momentos importantes.
- Variar entre videos de la misma marca: no repetir las mismas tarjetas, gráficos ni b-roll.

**Cámara**
- Un solo cambio de zoom a la vez, siempre de corte a corte. Tres zooms en dos segundos se ven raros.
- Disolvencia solo entre planos con el mismo encuadre. Si cambia el zoom o entra o sale el blanco y negro, corte seco; disolver dos zooms distintos da doble imagen.
- Blanco y negro: una vez por video como mucho, en una frase corta de remate. Nunca en el estilo editorial (solo titulares).

**Sonido**
- Efectos solo en momentos clave, suaves y por debajo de la voz. Nunca más de dos casi juntos y ninguno tapa el inicio de una palabra.
- Música solo si el usuario la pide o la entrega.

**Cosas que no, salvo que el usuario las pida:** emojis, confeti, brillos de partículas, glow, sonidos de caricatura, clips de stock con gente posando, texto pegado al borde de su caja.

## 5. Biblioteca de b-roll, música y sonidos

No viene incluida. Va en `biblioteca/` dentro de la carpeta del video, en `$KIT/biblioteca/` o donde indique la variable `LIB`, con subcarpetas `video/broll/`, `video/overlays_luz/`, `musica/`. Antes de descargar cualquier archivo, pide permiso al usuario indicando nombre, origen y tamaño, y confirma en la página de origen que la licencia permite el uso que se le va a dar. Detalle en `references/biblioteca.md`.

## 6. Entrega

En el mensaje de entrega incluye:
- Ruta del video, duración y qué lleva cada tramo, en una lista corta.
- Qué se revisó (fotogramas) y qué no: sincronía, cortes de audio, cámara y sonido necesitan la revisión del usuario.
- Frases dudosas de la transcripción, textos que la persona no dice literalmente y gráficos ilustrativos.
- En anuncios con promesas, cifras o casos: que no se agregaron avisos legales porque no se tienen.
- Si se usó un logo provisional o una fuente de reemplazo.
- Las decisiones que le tocan al usuario, con opciones y una recomendación.
