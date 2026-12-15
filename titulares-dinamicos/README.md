# Titulares Dinámicos

Skill para Claude que edita videos verticales 9:16 de una persona hablando a cámara usando solo tipografía. Todo el texto del video va en **titulares con efecto**, encadenados de principio a fin, uno cada 2 o 2.5 segundos: una palabra enorme, otras diminutas, sans gruesa mezclada con cursiva con serifa, líneas escalonadas que se arman palabra por palabra y letras que pasan por detrás y por delante de la persona, cambiando de sitio en cada titular. No lleva subtítulos aparte (opcionales con `CAPS="mini"`).

Sin tarjetas, cajas de color ni emojis. Todo se dibuja con Python (Pillow y numpy) y ffmpeg.

## Requisitos

- macOS o Linux, Python 3.10 o superior y ffmpeg
- En macOS, las herramientas de línea de comandos de Xcode (`xcode-select --install`) para recortar a la persona con Apple Vision. En Linux se usa `rembg` (`./instalar.sh --rembg`).

## Instalación

```bash
git clone <URL de este repositorio> titulares-dinamicos
cd titulares-dinamicos
./instalar.sh                 # añade --claude-code para enlazarlo en ~/.claude/skills
```

## Uso

Con el skill instalado, pídeselo a Claude:

> Ponle titulares dinámicos a este video. El original está en ~/Videos/reel.mov y la marca usa dorado #C9A668.

A mano:

```bash
python3 scripts/nueva_marca.py mimarca --nombre "Mi Marca" --acento "#C9A668"
mkdir ~/Videos/reel1 && cd ~/Videos/reel1
python3 <skill>/scripts/preparar.py ~/Videos/reel.mov
cp <skill>/plantillas/conf_titulares.py conf.py        # se edita con las frases y la tabla TITULARES
python3 <skill>/motor/render.py test 0.5 2.0
python3 <skill>/motor/render.py /tmp/x.mp4 && PURA=1 python3 <skill>/motor/master.py /tmp/x.mp4 reel1_v1.mp4
```

Las instrucciones que sigue Claude están en [SKILL.md](SKILL.md) y en `references/guia.md`.

## Licencias

El código se publica bajo la licencia MIT (ver [LICENSE](LICENSE)). Las fuentes incluidas tienen licencia SIL Open Font License 1.1 (ver [FUENTES.md](FUENTES.md)).
