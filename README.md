# Skills de Claude

Skills para editar videos verticales 9:16 de una persona hablando a cámara (reels, TikToks, Shorts, anuncios). Cada carpeta es un skill completo e independiente, con su motor en Python, su instalador y una prueba.

| Skill | Qué hace |
|---|---|
| [video-maker-dopaminico](video-maker-dopaminico/) | Edición con estilo dopamínico para cualquier marca: cortes sin pausas, subtítulos palabra a palabra, tarjetas animadas, titulares con letras detrás y delante de la persona, b-roll, efectos de sonido, cierre con llamado a la acción y portada. |
| [titulares-dinamicos](titulares-dinamicos/) | Edición solo con texto: todo lo que dice la persona se convierte en titulares de tipografía mixta que entran palabra por palabra, cambian de sitio y pasan por detrás y por delante de la persona. |

## Cómo usarlos

1. Descarga o clona este repositorio.
2. Entra a la carpeta del skill que quieras y ejecuta `./instalar.sh`. Instala las dependencias de Python, compila las herramientas de macOS y corre una prueba.
3. Agrega la carpeta como skill en Claude, o indícale a Claude Code la ruta de la carpeta y pídele el video.

Cada skill explica sus requisitos y su flujo de trabajo en su propio `README.md` y `SKILL.md`.

## Licencias

El código se publica bajo la licencia MIT (ver [LICENSE](LICENSE)). Las fuentes incluidas tienen licencia SIL Open Font License 1.1; el detalle está en el `FUENTES.md` de cada skill.
