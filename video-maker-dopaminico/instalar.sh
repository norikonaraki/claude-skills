#!/usr/bin/env bash
# Instala lo que necesita Video Maker Dopamínico y comprueba que funciona.
#   ./instalar.sh                 dependencias de Python, herramientas de macOS y prueba
#   ./instalar.sh --rembg         además instala rembg (máscara de persona fuera de macOS y portadas con fondo desenfocado)
#   ./instalar.sh --claude-code   además enlaza el skill en ~/.claude/skills para usarlo desde Claude Code
#   ./instalar.sh --sin-prueba    no corre la prueba final
set -u
cd "$(dirname "$0")"; KIT="$(pwd)"; mkdir -p tools/bin
REMBG=0; CC=0; PRUEBA=1
for a in "$@"; do case "$a" in --rembg) REMBG=1;; --claude-code) CC=1;; --sin-prueba) PRUEBA=0;; *) echo "opción desconocida: $a"; exit 2;; esac; done
ok(){ printf "  ok     %s\n" "$1"; }; falta(){ printf "  FALTA  %s\n" "$1"; FALLOS=$((FALLOS+1)); }; FALLOS=0

echo "1. Programas base"
PY="$(command -v python3 || true)"
if [ -n "$PY" ]; then ok "python3 ($($PY -c 'import sys; print(".".join(map(str,sys.version_info[:3])))'))"; else falta "python3: instálalo desde python.org o con 'brew install python'"; fi
if command -v ffmpeg >/dev/null; then ok "ffmpeg"; else
  if [ "$(uname)" = "Darwin" ] && command -v brew >/dev/null; then echo "  instalando ffmpeg con Homebrew..."; brew install ffmpeg && ok "ffmpeg" || falta "ffmpeg"
  else falta "ffmpeg: 'brew install ffmpeg' en macOS, 'sudo apt install ffmpeg' en Linux"; fi
fi
[ -z "$PY" ] && { echo "Instala python3 y vuelve a correr este script."; exit 1; }

echo "2. Paquetes de Python"
pipi(){ "$PY" -m pip install -q "$@" 2>/dev/null || "$PY" -m pip install -q --user "$@" 2>/dev/null || "$PY" -m pip install -q --break-system-packages "$@"; }
if pipi -r requirements.txt; then ok "pillow, numpy, soundfile, faster-whisper"; else falta "paquetes de requirements.txt (prueba dentro de un entorno virtual: python3 -m venv .venv && source .venv/bin/activate)"; fi
if [ $REMBG = 1 ]; then pipi rembg onnxruntime && ok "rembg" || falta "rembg"; fi

echo "3. Herramientas de macOS (máscara de persona, cara, aislamiento de voz)"
if [ "$(uname)" = "Darwin" ]; then
  if command -v swiftc >/dev/null; then
    for t in seg face isolate; do
      if swiftc -O "tools/$t.swift" -o "tools/bin/$t" 2>/tmp/vmd_swift.log; then ok "tools/bin/$t"; else falta "tools/bin/$t (detalle en /tmp/vmd_swift.log)"; fi
    done
  else falta "swiftc: corre 'xcode-select --install' y vuelve a correr este script. Sin esto no hay b-roll detrás de la persona"; fi
else
  echo "  no es macOS: estas herramientas usan Apple Vision. Para el b-roll detrás de la persona usa ./instalar.sh --rembg"
fi

echo "4. Fuentes"
n=$(ls fuentes/*.ttf 2>/dev/null | wc -l | tr -d ' '); [ "$n" -ge 6 ] && ok "Montserrat ($n archivos en fuentes/)" || falta "fuentes/ incompleta"

if [ $CC = 1 ]; then
  echo "5. Claude Code"
  mkdir -p "$HOME/.claude/skills"; D="$HOME/.claude/skills/video-maker-dopaminico"
  if [ -e "$D" ] && [ ! -L "$D" ]; then echo "  ya existe $D y no es un enlace: no lo toco"; else ln -sfn "$KIT" "$D" && ok "enlazado en $D"; fi
fi

if [ $PRUEBA = 1 ] && command -v ffmpeg >/dev/null; then
  echo "Prueba: edita un video sintético en los dos modos (tarda cerca de un minuto)"
  if "$PY" scripts/prueba.py; then ok "prueba completa"; else falta "la prueba no pasó: revisa el mensaje de arriba"; fi
fi
echo
[ $FALLOS = 0 ] && echo "Instalación lista." || echo "Instalación con $FALLOS pendiente(s): revisa las líneas marcadas con FALTA."
exit $FALLOS
