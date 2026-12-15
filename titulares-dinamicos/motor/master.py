"""Paso final: mezcla la música (si hay) bajo la voz y deja el volumen en -15 LUFS.
Uso, dentro de la carpeta de proyecto (proyectos/<nombre>/ en el skill):  python3 <skill>/motor/master.py <video_del_render.mp4> <salida.mp4>
Variables:  MUS=ruta/musica.mp3  activa la música (sin MUS el video queda sin música)
            MLVL=-15  nivel de la música respecto a la voz en dB;  MDUCK=6  cuánto baja mientras se habla;  MOFF=0  segundo de inicio de la canción
            PURA=1  solo ganancia fija: la voz no se comprime ni se limita"""
import subprocess, sys, re, numpy as np, soundfile as sf
vid, out = sys.argv[1], sys.argv[2]
import os
MUS = os.environ.get("MUS", "")
OFF = os.environ.get("MOFF", "0")
LVL = float(os.environ.get("MLVL", "-15")); DUCK = float(os.environ.get("MDUCK", "6"))
SR = 48000
v, _ = sf.read("mix.wav")                      # voz + efectos del render
if MUS and not os.path.isfile(MUS): sys.exit(f"No existe la música {MUS}")
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", OFF, "-i", MUS, "-af", "highpass=f=90", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout if MUS else b""
m = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)[:len(v)]
if len(m) < len(v): m = np.r_[m, np.zeros((len(v) - len(m), 2))]
# envolvente de la voz para que la música baje mientras se habla
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(2400) / 2400, "same"))
act = (e > 10 ** (-38 / 20)).astype(float)
g = np.empty_like(act); a_up, a_dn = np.exp(-1 / (0.5 * SR)), np.exp(-1 / (0.08 * SR)); s = 0.0
for i, x in enumerate(act):
    c = a_dn if x > s else a_up; s = c * s + (1 - c) * x; g[i] = s
duck = 10 ** (-DUCK * g / 20)
vr = np.sqrt((v[act > 0] ** 2).mean()); mr = np.sqrt((m ** 2).mean())
if mr > 0: m *= (vr / mr) * 10 ** (LVL / 20)               # musica ~19 dB bajo la voz (y 5 dB menos mientras habla)
fi, fo = int(1.0 * SR), int(2.5 * SR)
m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = v + m * duck[:, None]
sf.write("mix_musica.wav", mix, SR)
def lufs(f, af=""):
    r = subprocess.run(["ffmpeg", "-i", f, "-af", (af + "," if af else "") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
gain = 0.0
if os.environ.get("PURA"):
    I, P = lufs("mix_musica.wav"); gain = min(-15 - I, -1.0 - P)   # ganancia fija: la voz no se comprime ni se limita
    chain = f"volume={gain}dB"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", "mix_musica.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", chain, "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", out], check=True)
    print("ganancia fija %.1f dB" % gain, "| final:", lufs(out)); sys.exit(0)
for _ in range(3):
    chain = f"volume={gain}dB,alimiter=limit=0.79:attack=4:release=80:level=disabled"
    I, P = lufs("mix_musica.wav", chain); gain += -15 - I
chain = f"volume={gain}dB,alimiter=limit=0.79:attack=4:release=80:level=disabled"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", "mix_musica.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", chain, "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", out], check=True)
print("final:", lufs(out))
