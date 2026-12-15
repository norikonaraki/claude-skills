"""Prueba de instalación: genera un video sintético de 8 s, lo edita en los dos modos con la marca demo y confirma que todo corre.
Uso: python3 <skill>/scripts/prueba.py [carpeta_de_salida]     (por defecto una carpeta temporal)
Deja fotogramas de prueba y dos mp4 cortos. No necesita faster-whisper ni la máscara de persona."""
import os, sys, json, subprocess, tempfile, numpy as np, soundfile as sf
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="vmd_prueba_")
py = sys.executable; env = dict(os.environ, MARCA="demo")
def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-3000:]); sys.exit(f"FALLÓ: {' '.join(cmd)}")
    return r.stdout
# "voz" sintética: ráfagas de tono con silencios, para que el recorte de pausas y los tiempos por palabra tengan algo que medir
SR = 48000; D = 8.0; t = np.arange(int(D * SR)) / SR; x = np.zeros_like(t)
palabras = [(0.40, "Esto"), (0.75, "es"), (1.00, "una"), (1.30, "prueba"), (1.75, "del"), (2.00, "skill."),
            (3.00, "Tres"), (3.35, "pasos"), (3.80, "y"), (4.00, "listo."), (5.00, "Toca"), (5.40, "el"), (5.65, "botón"), (6.10, "de"), (6.35, "abajo.")]
for a, _ in palabras:
    i0 = int(a * SR); n = int(0.22 * SR); x[i0:i0 + n] += 0.25 * np.sin(2 * np.pi * 180 * t[:n]) * np.hanning(n)
x += 0.0005 * np.random.default_rng(1).standard_normal(len(x))
for modo in ("dopamina", "motion"):
    d = os.path.join(out, modo); sub = os.path.join(d, "a") if modo == "dopamina" else d; os.makedirs(sub, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r=30:d={D}", "-vf", "eq=brightness=-0.25:saturation=0.5,format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", os.path.join(sub, "base.mp4")], check=True)
    sf.write(os.path.join(sub, "voice.wav"), np.c_[x, x], SR); sf.write(os.path.join(sub, "a.wav"), x[::3], 16000)
# ---------------- modo dopamina ----------------
d = os.path.join(out, "dopamina")
frases = [(0.30, 2.40), (2.90, 4.40), (4.90, 6.75)]
W_ = [dict(s=a, e=b, t="", w=[(p, p + 0.22, " " + w) for p, w in palabras if a <= p < b]) for a, b in frases]
json.dump(W_, open(os.path.join(d, "a", "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
open(os.path.join(d, "conf.py"), "w", encoding="utf-8").write('''from fx import *
from gfx import *
import ui, kit
MARCA = "demo"
TAKES = {"a": dict(base="a/base.mp4", voice="a/voice.wav", asr="a/a.wav", words="a/words.json", zoom=1.0)}
SENTS = [("a", 0.30, 2.40, 1.00), ("a", 2.90, 4.40, 1.08), ("a", 4.90, 6.75, 1.00)]
CIERRE = "cta"
def build(R):
    K = kit.Kit(R); sr = R.sent_range; cue = R.cue
    s0, e0 = sr(0); K.titular("Esto es", "UNA PRUEBA", s0, cue("prueba", s0) - 0.1, e0 - 0.3); R.fx(cue("prueba", s0), "sub")
    s1, e1 = sr(1); R.BW.append((s1, e1))
    s2, e2 = sr(2); rows = [("Instalar", 0.2), ("Preparar", 0.6), ("Renderizar", 1.0)]
    K.card(lambda tl: ui.req_card(tl, rows, titulo="PASOS"), s2, cue("botón", s2) - 0.2, nocap=True)
    K.button(cue("botón", s2) - 0.1, cue("abajo", s2), e2 - 0.3)
''')
run([py, os.path.join(KIT, "dopamina", "render.py"), "plan"], d)
run([py, os.path.join(KIT, "dopamina", "render.py"), "test", "0.9", "2.6", "3.9", "5.2", "6.9"], d)
run([py, os.path.join(KIT, "dopamina", "render.py"), "tmp.mp4"], d)
env_m = dict(env, PURA="1"); r = subprocess.run([py, os.path.join(KIT, "dopamina", "master.py"), "tmp.mp4", "prueba_dopamina.mp4"], cwd=d, env=env_m, capture_output=True, text=True)
if r.returncode: print(r.stderr[-3000:]); sys.exit("FALLÓ: master.py")
os.remove(os.path.join(d, "tmp.mp4"))
print("modo dopamina: ok ->", os.path.join(d, "prueba_dopamina.mp4"))
# ---------------- modo motion ----------------
d = os.path.join(out, "motion")
open(os.path.join(d, "conf.py"), "w", encoding="utf-8").write('''MARCA="demo"
SRC="base.mp4"; VOICE="voice.wav"; ASR_WAV="a.wav"
NSRC=210; CUTS=[87,147]
SEG=[(0.30,2.40,"Esto es una prueba del skill."),(2.90,4.40,"Tres pasos y listo."),(4.90,6.75,"Toca el botón de abajo.")]
PAUSA=0.12; PAUSA_MARGEN=(0.04,0.06); VEL=1.08
BN=[(2.90,4.90)]; BOOM_GAIN=0.4
ENCUADRES=[1.08,1.28,1.03]; ENC_MIN=30; XF=0
def build():
    y=top("PRUEBA",[("EL SKILL FUNCIONA",0.4)],0.3,2.3,size=56,y=300); third(0.5,2.3)
    top(None,[("3 PASOS",2.95)],2.95,4.3,size=84,y=310)
    t0=4.95; t1=6.7; top(None,[("TOCA EL BOTÓN",t0)],t0,t1,size=60,y=310); countup(5.2,t1,1250,3000,pre="$",step=100)
''')
run([py, os.path.join(KIT, "motion", "render.py"), "test", "1.2", "3.5", "6.0"], d)
run([py, os.path.join(KIT, "motion", "render.py"), "logo"], d)
run([py, os.path.join(KIT, "motion", "render.py"), "prueba_motion.mp4"], d)
print("modo motion: ok ->", os.path.join(d, "prueba_motion.mp4"))
run([py, os.path.join(KIT, "scripts", "portada.py"), "demo", "t_1.2.jpg", "EL SKILL", "FUNCIONA", "1.0", "540", "portada.jpg"], d)
print("portada: ok"); print("Todo listo. Archivos de la prueba en", out)
