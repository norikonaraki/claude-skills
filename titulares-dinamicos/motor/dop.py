"""Recursos de biblioteca: b-roll en video detrás de la persona y overlays reales (luz, brillo) en modo screen.
La biblioteca se busca en la variable LIB, luego en biblioteca/ dentro de la carpeta del video y luego en biblioteca/ del skill."""
import subprocess, math, numpy as np
from PIL import Image
import os
_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = (os.environ.get("LIB") or next((d for d in (os.path.join(os.getcwd(), "biblioteca"), os.path.join(_KIT, "biblioteca")) if os.path.isdir(d)), os.path.join(_KIT, "biblioteca"))).rstrip("/") + "/"
W, H, FPS = 1080, 1920, 30
_c = {}
def frames(path, t0, dur, w, h, focus=0.5):
    k = (path, t0, dur, w, h, focus)
    if k not in _c:
        vf = f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*{focus}"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", path if os.path.isabs(path) else LIB + path, "-vf", vf,
                              "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        _c[k] = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return _c[k]
def back_video(path, src0, dur, h=1060, focus=0.5):
    """clip a todo el ancho arriba, con el borde inferior fundido (igual que las fotos detrás de la persona)"""
    w2, h2 = int(W * 1.1), int(h * 1.1)
    fr = frames(path, src0, dur + 0.5, w2, h2, focus)
    y = np.linspace(0, 1, h2)[:, None]; a = (np.clip((1 - y) / 0.32, 0, 1) ** 1.4 * np.ones((1, w2)) * 255).astype(np.uint8)
    am = Image.fromarray(a)
    def get(tl):
        im = Image.fromarray(fr[min(len(fr) - 1, int(tl * FPS))]).convert("RGBA"); im.putalpha(am); return im
    return get
def ymask(top=None, bottom=None):
    y = np.linspace(0, H, H)[:, None]; m = np.ones((H, 1), np.float32)
    if top: m *= np.clip((top[1] - y) / (top[1] - top[0]), 0, 1)       # visible arriba de top[0], se apaga en top[1]
    if bottom: m *= np.clip((y - bottom[0]) / (bottom[1] - bottom[0]), 0, 1)
    return m
def overlay(out, fr, tl, d, gain, ym=None):
    """mezcla en modo screen (el negro del clip desaparece)"""
    env = math.sin(math.pi * min(1, max(0, tl / d)))
    o = np.asarray(Image.fromarray(fr[min(len(fr) - 1, int(tl * FPS))]).resize((W, H), Image.BILINEAR), np.float32) * (gain * env)
    if ym is not None: o *= ym[:, :, None]
    b = np.asarray(out, np.float32)
    return Image.fromarray((255 - (255 - b) * (255 - o) / 255).clip(0, 255).astype(np.uint8))
# Rutas de overlays dentro de la biblioteca. Son opcionales: define las tuyas en conf.py si los usas.
LEAKF = os.environ.get("LEAKF", "video/overlays_luz/light_leak.mp4")
GLITTER = os.environ.get("GLITTER", "video/particulas/glitter.mp4")
