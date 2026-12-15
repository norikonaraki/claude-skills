"""Prepara un video original para editarlo. El original no se modifica.
Uso, dentro de la carpeta del video:
    python3 <skill>/scripts/preparar.py "ruta/original.mov" --modo dopamina [--toma a] [--idioma es] [--modelo small]
    python3 <skill>/scripts/preparar.py "ruta/original.mov" --modo motion   [--idioma es] [--modelo medium] [--voz-pura]

Modo dopamina: crea <toma>/base.mp4 (1080x1920, 30 fps, sin audio), <toma>/voice.wav (voz a 48 kHz, mejorada con mejorar_audio.py; el original queda en <toma>/voice_orig.wav),
               <toma>/a.wav (16 kHz mono) y <toma>/words.json (palabras con tiempos).
Modo motion:   crea base.mp4, voice.wav (voz limpia y nivelada, o tal cual con --voz-pura), a.wav, cortes.txt (cambios de toma
               detectados) y segmentos.txt (frases con tiempos, para corregir y pegar en SEG)."""
import sys, os, json, subprocess, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--modo", choices=["dopamina", "motion"], required=True)
ap.add_argument("--toma", default="a"); ap.add_argument("--idioma", default="es"); ap.add_argument("--modelo", default=None); ap.add_argument("--voz-pura", action="store_true"); ap.add_argument("--sin-mejora", action="store_true")
A = ap.parse_args()
if not os.path.isfile(A.src): sys.exit(f"No existe {A.src}")
run = lambda *c: subprocess.run(list(c), check=True)
VF = "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.05:saturation=0.97:brightness=-0.005,format=yuv420p"
out = A.toma if A.modo == "dopamina" else "."
os.makedirs(out, exist_ok=True); j = lambda n: os.path.join(out, n)
run("ffmpeg", "-v", "error", "-y", "-i", A.src, "-an", "-vf", VF, "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", j("base.mp4"))
if A.modo == "dopamina" or A.voz_pura:
    run("ffmpeg", "-v", "error", "-y", "-i", A.src, "-vn", "-ac", "2", "-ar", "48000", j("voice.wav"))
else:
    run("ffmpeg", "-v", "error", "-y", "-i", A.src, "-vn", "-af", "aformat=channel_layouts=stereo,highpass=f=80,afftdn=nr=8:nf=-45,acompressor=threshold=-20dB:ratio=2:attack=15:release=180,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2", j("voice.wav"))
if (A.modo == "dopamina" or A.voz_pura) and not A.sin_mejora:   # la voz siempre se mejora; el original queda en voice_orig.wav
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mejorar_audio.py"), j("voice.wav")], check=True)
run("ffmpeg", "-v", "error", "-y", "-i", A.src, "-vn", "-ac", "1", "-ar", "16000", j("a.wav"))
# cambios de toma: diferencia entre fotogramas a baja resolución
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", j("base.mp4"), "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); d = []; prev = None
while True:
    b = p.stdout.read(90 * 160)
    if len(b) < 90 * 160: break
    f = np.frombuffer(b, np.uint8).astype(np.float32); d.append(0 if prev is None else float(np.abs(f - prev).mean())); prev = f
d = np.array(d); cuts = []
for i in range(1, len(d)):
    lo = np.median(np.r_[d[max(1, i - 12):i], d[i + 1:i + 13]]) if len(d) > 3 else 0
    if d[i] > 2.0 and d[i] / max(lo, 0.15) > 4: cuts.append((i, round(i / 30, 2), round(d[i], 1), "claro" if d[i] >= 5.5 else "dudoso: revisar a ojo"))
open(j("cortes.txt"), "w").write(f"fotogramas {len(d)}\n" + "\n".join(f"{i}\t{t}s\t{v}\t{n}" for i, t, v, n in cuts) + "\n")
print("fotogramas", len(d), "| cambios de toma candidatos", len(cuts), "->", j("cortes.txt"))
try: from faster_whisper import WhisperModel
except ImportError:
    sys.exit("Listo sin transcripción: falta faster-whisper (corre instalar.sh). También puedes escribir las frases a mano en conf.py")
m = WhisperModel(A.modelo or ("small" if A.modo == "dopamina" else "medium"), compute_type="int8")
if A.modo == "dopamina":
    segs, _ = m.transcribe(j("a.wav"), language=A.idioma, word_timestamps=True); W_ = []
    for s in segs:
        W_.append(dict(s=s.start, e=s.end, t=s.text, w=[(w.start, w.end, w.word) for w in s.words])); print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
    json.dump(W_, open(j("words.json"), "w", encoding="utf-8"), ensure_ascii=False); print("listo:", j("words.json"), "(corrige cifras y nombres con REPL y FIX en conf.py)")
else:
    segs, _ = m.transcribe(j("a.wav"), language=A.idioma, vad_filter=True, vad_parameters=dict(min_silence_duration_ms=250))
    L = [f'({s.start:.2f},{s.end:.2f},"{s.text.strip()}"),' for s in segs]; open("segmentos.txt", "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(len(L), "segmentos -> segmentos.txt (corrígelos antes de pegarlos en SEG)")
