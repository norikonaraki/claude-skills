"""Prueba de instalación: genera un video sintético de 8 s, le pone titulares dinámicos con la marca demo y confirma que todo corre.
Uso: python3 <skill>/scripts/prueba.py [carpeta_de_salida]     (por defecto una carpeta temporal)
No necesita faster-whisper. Como el video sintético no tiene una persona, las líneas de detrás no se dibujan: es normal en esta prueba."""
import os, sys, json, subprocess, tempfile, numpy as np, soundfile as sf
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="titulares_prueba_")
py = sys.executable; env = dict(os.environ, MARCA="demo")
def run(cmd, cwd, extra=None):
    r = subprocess.run(cmd, cwd=cwd, env=dict(env, **(extra or {})), capture_output=True, text=True)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-3000:]); sys.exit(f"FALLÓ: {' '.join(cmd)}")
    return r.stdout
SR = 48000; D = 8.0; t = np.arange(int(D * SR)) / SR; x = np.zeros_like(t)
palabras = [(0.40, "Esto"), (0.75, "es"), (1.00, "una"), (1.30, "prueba"), (1.75, "del"), (2.00, "skill."),
            (3.00, "Tres"), (3.35, "pasos"), (3.80, "y"), (4.00, "listo."), (5.00, "Escríbeme"), (5.60, "hoy"), (6.00, "mismo.")]
for a, _ in palabras:
    i0 = int(a * SR); n = int(0.22 * SR); x[i0:i0 + n] += 0.25 * np.sin(2 * np.pi * 180 * t[:n]) * np.hanning(n)
x += 0.0005 * np.random.default_rng(1).standard_normal(len(x))
d = out; sub = os.path.join(d, "a"); os.makedirs(sub, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r=30:d={D}", "-vf", "eq=brightness=-0.25:saturation=0.5,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", os.path.join(sub, "base.mp4")], check=True)
sf.write(os.path.join(sub, "voice.wav"), np.c_[x, x], SR); sf.write(os.path.join(sub, "a.wav"), x[::3], 16000)
frases = [(0.30, 2.40), (2.90, 4.40), (4.90, 6.75)]
json.dump([dict(s=a, e=b, t="", w=[(p, p + 0.22, " " + w) for p, w in palabras if a <= p < b]) for a, b in frases], open(os.path.join(sub, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
open(os.path.join(d, "conf.py"), "w", encoding="utf-8").write('''from fx import *
from gfx import *
import ui, kit
MARCA = "demo"
TAKES = {"a": dict(base="a/base.mp4", voice="a/voice.wav", asr="a/a.wav", words="a/words.json", zoom=1.0)}
SENTS = [("a", 0.30, 2.40, 1.00), ("a", 2.90, 4.40, 1.08), ("a", 4.90, 6.75, 1.00)]
CIERRE = "logo"
TITULARES = [
    dict(frase=0, arriba=[("Esto es", "s", "esto", -0.6), ("una prueba", "k", "una")], abajo=[("del", "xs", "del", -0.8), ("skill", "b", "skill")]),
    dict(frase=2, abajo=[("Escríbeme", "kf", "escríbeme"), ("hoy", "b", "hoy")], oscurecer=0),
]
def build(R):
    kit.titulares(R, TITULARES); R.BW.append(R.sent_range(1))
''')
R = os.path.join(KIT, "motor", "render.py")
run([py, R, "plan"], d); run([py, R, "test", "0.5", "1.6", "3.3", "5.9", "7.5"], d); run([py, R, "tmp.mp4"], d)
run([py, os.path.join(KIT, "motor", "master.py"), "tmp.mp4", "prueba_titulares.mp4"], d, dict(PURA="1")); os.remove(os.path.join(d, "tmp.mp4"))
print("Todo listo. Fotogramas en", os.path.join(d, "test"), "y video en", os.path.join(d, "prueba_titulares.mp4"))
