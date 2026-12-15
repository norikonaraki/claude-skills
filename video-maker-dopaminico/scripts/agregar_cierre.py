"""Agrega la pantalla final a un video YA renderizado, sin rehacerlo. Genera un archivo nuevo y no toca el original.
Uso: python3 <skill>/scripts/agregar_cierre.py <video.mp4> <salida.mp4> [--marca demo] [--cierre cta|logo]
cta: pantalla oscura con el llamado a la acción de la ficha de marca. logo: logo animado."""
import sys, os, subprocess, tempfile, argparse, numpy as np, soundfile as sf
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--marca", default=None); ap.add_argument("--cierre", default="cta", choices=["cta", "logo"])
A = ap.parse_args(); src, out = os.path.abspath(A.src), os.path.abspath(A.out)
if A.marca: os.environ["MARCA"] = A.marca
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(KIT, "dopamina"), os.path.join(KIT, "comun")]
import cierre, sfx
W, H, FPS, SR = 1080, 1920, 30, 48000; DUR = cierre.TAIL[A.cierre]; fn = cierre.por_nombre(A.cierre); tmp = tempfile.mkdtemp()
b = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.2", "-i", src, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
last = Image.frombuffer("RGB", (W, H), b[-W * H * 3:], "raw", "RGB", 0, 1).copy()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", tmp + "/ec.mp4"], stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): p.stdin.write(fn(k / FPS, last).tobytes())
p.stdin.close(); p.wait()
s = sfx.track([(0.35, "sub")], DUR + 0.1, SR)[:int(DUR * SR)] * 10 ** (7.5 / 20)
sf.write(tmp + "/ec.wav", np.c_[s, s], SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp + "/ec.mp4", "-i", tmp + "/ec.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", tmp + "/ec_av.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", tmp + "/ec_av.mp4", "-filter_complex",
    f"[0:v]fps=30,scale={W}:{H},format=yuv420p[v0];[1:v]format=yuv420p[v1];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
print("ok", out)
