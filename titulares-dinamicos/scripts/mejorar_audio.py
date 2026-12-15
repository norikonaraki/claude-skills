"""Mejora la voz de una toma y deja la mejor versión como <toma>/voice.wav. El original se guarda en <toma>/voice_orig.wav.
Uso, dentro de la carpeta de proyecto:
    python3 <skill>/scripts/mejorar_audio.py [a/voice.wav] [--fuerza auto|suave|media|fuerte] [--aislar auto|si|no] [--restaurar]
Qué hace: mide el ruido de fondo y la voz; quita retumbe grave, reduce el ruido según lo que midió, aclara un poco la voz,
empareja el volumen entre frases con una compresión suave y deja el nivel en -16 LUFS sin recortar picos.
Con ruido fuerte, y si existe tools/bin/isolate (macOS), prueba además el aislamiento de voz de Apple y se queda con la versión de mejor relación voz/ruido.
La duración y la posición de cada palabra no cambian: los cortes medidos siguen valiendo. preparar.py lo ejecuta solo.
Imprime las medidas de antes y después. El oído decide: escucha voice.wav contra voice_orig.wav antes del render."""
import sys, os, re, subprocess, argparse, shutil, numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument("wav", nargs="?", default="a/voice.wav")
ap.add_argument("--fuerza", default="auto", choices=["auto", "suave", "media", "fuerte"]); ap.add_argument("--aislar", default="auto", choices=["auto", "si", "no"])
ap.add_argument("--restaurar", action="store_true")
A = ap.parse_args()
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ISO = os.path.join(KIT, "tools", "bin", "isolate")
d = os.path.dirname(A.wav) or "."; ORIG = os.path.join(d, "voice_orig.wav")
if A.restaurar:
    if not os.path.isfile(ORIG): sys.exit("No hay voice_orig.wav que restaurar")
    shutil.copyfile(ORIG, A.wav); print(f"Restaurada la voz original en {A.wav}"); sys.exit(0)
if not os.path.isfile(A.wav): sys.exit(f"No existe {A.wav}")
if not os.path.isfile(ORIG): shutil.copyfile(A.wav, ORIG)      # el original se guarda una sola vez y siempre se parte de él
SR = 48000

def medir(p):
    """ruido de fondo (ventanas más silenciosas), nivel de voz (ventanas más fuertes), sonoridad y pico"""
    x, sr = sf.read(p, always_2d=True); m = x.mean(1); n = int(0.05 * sr); k = len(m) // n
    r = 20 * np.log10(np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9)
    ruido = float(np.percentile(r, 8)); voz = float(np.percentile(r, 90))
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    return dict(ruido=ruido, voz=voz, snr=voz - ruido, lufs=I, pico=P, n=len(m), sr=sr)

def ff(src, dst, af):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-ac", "2", dst], check=True)

def alinear(dst, n):
    """misma duración y misma posición que el original: si un filtro desplazó la voz, se corrige"""
    y, _ = sf.read(dst, always_2d=True); o, _ = sf.read(ORIG, always_2d=True)
    L = min(len(y), len(o), SR * 30); a = o[:L].mean(1); b = y[:L].mean(1)
    c = np.fft.irfft(np.fft.rfft(a, 2 * L) * np.conj(np.fft.rfft(b, 2 * L))); M = 4800
    lag = int(np.argmax(np.r_[c[-M:], c[:M + 1]])) - M          # muestras que hay que retrasar la versión procesada
    if lag > 0: y = np.r_[np.zeros((lag, y.shape[1])), y]
    elif lag < 0: y = y[-lag:]
    y = y[:n] if len(y) >= n else np.r_[y, np.zeros((n - len(y), y.shape[1]))]
    sf.write(dst, y, SR, subtype="PCM_24"); return lag

m0 = medir(ORIG)
fuerza = A.fuerza
if fuerza == "auto": fuerza = "suave" if m0["snr"] >= 45 else "media" if m0["snr"] >= 32 else "fuerte"
NR = dict(suave=6, media=11, fuerte=16)[fuerza]; nf = int(min(-20, max(-80, round(m0["ruido"] + 3))))
PULIR = ("equalizer=f=220:t=q:w=1.1:g=-1.5,equalizer=f=4200:t=q:w=0.9:g=1.5,"          # menos caja en los graves medios, un poco más de claridad
         "acompressor=threshold=-18dB:ratio=1.5:attack=15:release=200:knee=6:makeup=1")   # empareja frases sin aplastar ni subir el ruido
LIMPIAR = f"highpass=f=70,afftdn=nr={NR}:nf={nf}:tn=0,"
cand = {}
tmp = lambda n: os.path.join(d, f"_voz_{n}.wav")
ff(ORIG, tmp("limpia"), LIMPIAR + PULIR); cand["limpia"] = tmp("limpia")
usar_iso = os.path.isfile(ISO) and (A.aislar == "si" or (A.aislar == "auto" and m0["snr"] < 32))
if usar_iso:
    try:
        subprocess.run([ISO, ORIG, tmp("iso0"), "85"], check=True, capture_output=True)   # 85: deja algo de sala para que no suene hueca
        ff(tmp("iso0"), tmp("aislada"), "highpass=f=70," + PULIR); cand["aislada"] = tmp("aislada"); os.remove(tmp("iso0"))
    except (OSError, subprocess.CalledProcessError) as e: print("aislamiento de voz no disponible:", e)
res = {}
for k, p in cand.items():
    lag = alinear(p, m0["n"]); m = medir(p); g = min(-16 - m["lufs"], -1.5 - m["pico"])   # ganancia fija: sin limitador ni recorte
    y, _ = sf.read(p, always_2d=True); sf.write(p, y * 10 ** (g / 20), SR, subtype="PCM_24"); res[k] = dict(medir(p), lag=lag)
mejor = max(res, key=lambda k: res[k]["snr"])
if "aislada" in res and res["aislada"]["snr"] - res["limpia"]["snr"] < 6 and A.aislar != "si": mejor = "limpia"   # el aislamiento solo si gana con claridad
f = lambda m: f"ruido {m['ruido']:6.1f} dB | voz {m['voz']:6.1f} dB | voz sobre ruido {m['snr']:5.1f} dB | {m['lufs']:6.1f} LUFS | pico {m['pico']:5.1f} dB"
print("original:", f(m0))
for k, m in res.items(): print(f"{k:8s}:", f(m), "| desfase corregido", m["lag"], "muestras" if m["lag"] else "")
if res[mejor]["snr"] <= m0["snr"] + 0.5 and abs(m0["lufs"] + 16) < 1.5:
    shutil.copyfile(ORIG, A.wav); print("La voz original ya está limpia y a buen nivel: se deja sin cambios.")
else:
    shutil.copyfile(cand[mejor], A.wav); print(f"Elegida: {mejor} (reducción de ruido {fuerza}). Guardada en {A.wav}; original en {ORIG}.")
for p in cand.values(): os.remove(p)
x, _ = sf.read(A.wav, always_2d=True); assert len(x) == m0["n"], "la duración cambió"
print("Escucha el resultado contra el original antes del render. Si suena metálico o hueco: --fuerza suave, --aislar no o --restaurar.")
