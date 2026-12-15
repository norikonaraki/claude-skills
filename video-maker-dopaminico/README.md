# Video Maker Dopamínico

Skill para Claude que edita videos verticales 9:16 de una persona hablando a cámara (reels, TikToks, Shorts, anuncios) con estilo dopamínico, para cualquier marca. Le das el video original y la marca, y Claude entrega el mp4 editado.

Qué hace:

- Cortes limpios sin pausas, medidos con la voz real
- Subtítulos palabra a palabra, con la palabra activa resaltada
- Tarjetas tipo app animadas, titulares, listas y gráficos animados (contadores, barras, líneas de tiempo)
- Titulares con letras que pasan por detrás y por delante de la persona
- B-roll detrás de la persona con máscara
- Encuadres que cambian entre tramos, zooms de golpe, blanco y negro de remate
- Efectos de sonido sintetizados y música opcional con ducking
- Cierre con llamado a la acción o logo animado, y portada

Todo se dibuja con Python (Pillow y numpy) y ffmpeg. No usa editores de video ni servicios externos.

## Dos modos

| Modo | Para qué |
|---|---|
| `dopamina` | Anuncios y ganchos de alto estímulo: tarjetas claras, titulares grandes, subtítulos en mayúsculas con caja de color, botón con cursor, pantalla final de llamado a la acción |
| `motion` | Series y contenido educativo: título arriba, listas, gráficos sobre el video, encuadres dinámicos, logo animado al final |

Los dos leen la misma ficha de marca (colores, fuentes, logo, textos).

## Requisitos

- macOS o Linux
- Python 3.10 o superior
- ffmpeg
- En macOS, las herramientas de línea de comandos de Xcode (`xcode-select --install`) para compilar la máscara de persona con Apple Vision. En Linux se usa `rembg`.

## Instalación

```bash
git clone <URL de este repositorio> video-maker-dopaminico
cd video-maker-dopaminico
./instalar.sh
```

El instalador pone los paquetes de Python, compila las herramientas de macOS y edita un video sintético en los dos modos para confirmar que todo funciona. Opciones:

- `./instalar.sh --claude-code` enlaza el skill en `~/.claude/skills/video-maker-dopaminico` para usarlo desde Claude Code.
- `./instalar.sh --rembg` instala `rembg` (máscara de persona fuera de macOS y portadas con fondo desenfocado).

Para usarlo en la app de Claude, descarga el archivo `video-maker-dopaminico.skill` de la sección Releases y agrégalo como skill.

## Uso

Con el skill instalado, pídeselo a Claude con tus palabras:

> Edita este video como anuncio dopamínico para mi marca. El original está en ~/Videos/anuncio.mov y el logo en ~/Marca/.

Claude crea la ficha de tu marca, prepara el video, te muestra fotogramas de prueba y renderiza. Las instrucciones que sigue están en [SKILL.md](SKILL.md) y en `references/`.

También se puede usar a mano:

```bash
python3 scripts/nueva_marca.py mimarca --nombre "Mi Marca" --rol "Lo que hago" --usuario @mimarca --acento "#2EC4B6"
mkdir ~/Videos/reel1 && cd ~/Videos/reel1
python3 <skill>/scripts/preparar.py ~/Videos/anuncio.mov --modo dopamina
cp <skill>/plantillas/conf_dopamina.py conf.py      # y se edita con las frases y tiempos del video
python3 <skill>/dopamina/render.py test 1.0 5.0
python3 <skill>/dopamina/render.py /tmp/x.mp4 && PURA=1 python3 <skill>/dopamina/master.py /tmp/x.mp4 reel1_v1.mp4
```

## Estructura

```
SKILL.md            instrucciones para Claude
references/         guía de cada modo, ficha de marca y biblioteca
dopamina/           motor del modo dopamina
motion/             motor del modo motion
comun/              ficha de marca y cierre con logo, compartidos
scripts/            preparar, cortes, nueva_marca, portada, agregar_cierre, prueba
plantillas/         conf.py de partida para cada modo
marcas/demo/        marca de ejemplo
fuentes/            Montserrat
tools/              fuentes en Swift de las herramientas de macOS
```

## Qué no incluye

Videos de stock, música ni sonidos grabados. Los pones tú en una carpeta `biblioteca/`; revisa la licencia de cada archivo antes de usarlo. Detalle en `references/biblioteca.md`.

## Licencias

El código se publica bajo la licencia MIT (ver [LICENSE](LICENSE)). Las fuentes incluidas tienen licencia SIL Open Font License 1.1 (ver [FUENTES.md](FUENTES.md)).
