# Recursos gráficos del modo dopamina: texto, fotos, fondos y efectos de imagen. Colores y fuentes salen de la ficha de marca.
import numpy as np, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
D = os.path.dirname(os.path.abspath(__file__))      # carpeta del motor
KIT = os.path.dirname(D)                             # carpeta del skill
P = os.getcwd()                                      # carpeta del video (donde está conf.py)
sys.path.insert(0, os.path.join(KIT, "comun"))
import marca as _marca
BR, BDIR = _marca.cargar(conf_path=os.path.join(P, os.environ.get("CONF", "conf") + ".py"))
W, H, FPS = 1080, 1920, 30
NEON = GOLD = tuple(BR["acento"])                    # color de acento de la marca
WHITE = tuple(BR["claro"]); DARK = tuple(BR["oscuro"]); GLOW = None; GREEN = NEON; RED = (232, 42, 58); NAVY = (14, 32, 56)
_fc = {}
_UI_ALT = {"Regular": ["Medium", "SemiBold", "Bold"], "Medium": ["SemiBold", "Regular", "Bold"], "SemiBold": ["Bold", "Medium"],
           "Bold": ["SemiBold", "ExtraBold"], "ExtraBold": ["Black", "Bold"], "Black": ["ExtraBold", "Bold"]}
def _ui_path(weight):
    """fuente sans de tarjetas y titulares: la familia fuente_ui de la marca, con el peso más cercano que exista"""
    fam = BR.get("fuente_ui") or "Montserrat"
    for wt in [weight] + _UI_ALT.get(weight, []):
        for ext in (".otf", ".ttf"):
            for d in (BDIR, _marca.FUENTES, os.path.expanduser("~/Library/Fonts"), os.path.expanduser("~/.fonts")):
                p = os.path.join(d, f"{fam}-{wt}{ext}")
                if os.path.isfile(p): return p
    if fam != "Montserrat":
        print(f"aviso: no encontré {fam}-{weight}; uso Montserrat", file=sys.stderr); BR["fuente_ui"] = "Montserrat"; return _ui_path(weight)
    raise FileNotFoundError(f"Falta Montserrat-{weight} en {_marca.FUENTES}")
def font(name, size):
    """font("S-Black", 60): sans de la marca (fuente_ui). font("Serif", 76): fuente de apoyo de la marca. font("Black", 60): Montserrat del kit."""
    k = (name, size)
    if k not in _fc:
        if name.startswith("S-"): _fc[k] = ImageFont.truetype(_ui_path(name[2:]), size)
        elif name.startswith("Serif"):
            _fc[k] = _marca.con_peso(ImageFont.truetype(_marca.ruta_fuente(BR["fuente_apoyo"], BDIR), size), 600 if name == "Serif" else 800)
        else:
            p = name if os.path.isabs(name) else os.path.join(_marca.FUENTES, f"Montserrat-{name}.ttf")
            _fc[k] = ImageFont.truetype(p, size)
    return _fc[k]
EMO = "/System/Library/Fonts/Apple Color Emoji.ttc"
_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        f = ImageFont.truetype(EMO, 160); im = Image.new("RGBA", (420, 220), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()); r = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _ec[k]
def ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def back(p):  # sobrepaso (pop)
    p = min(1, max(0, p)); c = 1.9; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

# ---------- texto ----------
def text_img(txt, fnt, fill=WHITE, shadow=True, glow=None, stroke=0, track=0):
    """caja vertical fija por metricas de la fuente: todas las palabras comparten linea base.
    im.info["base"] = y de la linea base dentro de la imagen"""
    bb = fnt.getbbox(txt); asc, desc = fnt.getmetrics()
    w = bb[2] - bb[0] + 2 * stroke + 100 + track * len(txt); h = asc + desc + 2 * stroke + 100
    x0, y0 = 50 - bb[0] + stroke, 50 + stroke
    def draw_on(dd, col, st=stroke, stc=None):
        if track:
            x = x0
            for ch in txt:
                dd.text((x, y0), ch, font=fnt, fill=col, stroke_width=st, stroke_fill=stc or col); x += fnt.getlength(ch) + track
        else:
            dd.text((x0, y0), txt, font=fnt, fill=col, stroke_width=st, stroke_fill=stc or col)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        for bl, al, dy in ((26, 165, 4), (10, 120, 3), (2, 70, 1)):
            sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); draw_on(ImageDraw.Draw(sh), (0, 0, 0, al), st=stroke + 1)
            sh = sh.filter(ImageFilter.GaussianBlur(bl)); out.alpha_composite(sh, (0, dy))
    if glow:
        g = Image.new("RGBA", out.size, (0, 0, 0, 0)); draw_on(ImageDraw.Draw(g), glow + (255,), st=stroke + 2)
        out = Image.alpha_composite(out, g.filter(ImageFilter.GaussianBlur(14)))
    draw_on(ImageDraw.Draw(out), fill)
    out.info["base"] = y0 + asc
    return out  # margen de 30 px alrededor

def paste_c(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2))) if (0 <= int(cx - im.width / 2) and 0 <= int(cy - im.height / 2) and int(cx - im.width / 2) + im.width <= W and int(cy - im.height / 2) + im.height <= H) else _paste_clip(canvas, im, int(cx - im.width / 2), int(cy - im.height / 2))
def _paste_clip(canvas, im, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + im.width), min(H, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    canvas.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

# ---------- fotos ----------
_ph = {}
def photo(name, w, h, radius=26, border=0):
    k = (name, w, h, radius, border)
    if k not in _ph:
        im = Image.open(os.path.join(P, "fotos", name + ".jpg")).convert("RGB")
        im = ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255); im.putalpha(m)
        if border:
            b = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
            ImageDraw.Draw(b).rounded_rectangle([0, 0, b.width - 1, b.height - 1], radius + border, fill=(255, 255, 255, 255)); b.alpha_composite(im, (border, border)); im = b
        sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0)); ms = Image.new("L", sh.size, 0)
        ImageDraw.Draw(ms).rounded_rectangle([40, 52, 40 + im.width, 52 + im.height], radius, fill=150); sh.putalpha(ms.filter(ImageFilter.GaussianBlur(18)))
        sh.alpha_composite(im, (40, 40)); _ph[k] = sh
    return _ph[k]

# ---------- fondos de escena ----------
_bg = {}
def bg(kind):
    if kind in _bg: return _bg[kind]
    rng = np.random.default_rng(3)
    if kind == "navy":
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        r = np.sqrt(x ** 2 + (y - 0.35) ** 2 * 2); base = np.clip(1 - r * 0.6, 0, 1)
        a = np.stack([NAVY[0] * (0.7 + 0.5 * base), NAVY[1] * (0.7 + 0.5 * base), NAVY[2] * (0.7 + 0.5 * base)], -1)
    elif kind == "tela":  # tela blanca arrugada con grano, como la referencia
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        f = (np.sin(x / 140 + y / 260) * 0.5 + np.sin(x / 61 - y / 190 + 1.3) * 0.3 + np.sin((x + y) / 330 + 2) * 0.6)
        v = 228 + f * 14; v += rng.normal(0, 9, (H, W)); a = np.stack([v, v, v * 1.005], -1)
    elif kind == "nube":  # gris nublado
        n = rng.normal(0, 1, (24, 14)); im = Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
        v = 150 + np.asarray(im, np.float32) * 0.45 + rng.normal(0, 5, (H, W)); a = np.stack([v, v, v], -1)
    _bg[kind] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); return _bg[kind]

# ---------- efectos de imagen ----------
def halftone(rgb, cell=9):
    g = np.asarray(rgb.convert("L"), np.float32) / 255.0; g = np.clip((g - 0.5) * 1.35 + 0.52, 0, 1)
    h, w = g.shape; hs, ws = h // cell, w // cell
    small = g[:hs * cell, :ws * cell].reshape(hs, cell, ws, cell).mean((1, 3))
    yy, xx = np.mgrid[0:cell, 0:cell]; dist = np.sqrt((xx - cell / 2 + 0.5) ** 2 + (yy - cell / 2 + 0.5) ** 2) / (cell * 0.72)
    dots = (dist[None, :, None, :] < (1 - small)[:, None, :, None]).reshape(hs * cell, ws * cell)
    out = np.full((h, w), 245, np.uint8); out[:hs * cell, :ws * cell][dots] = 18
    mix = (out.astype(np.float32) * 0.75 + g * 255 * 0.25).astype(np.uint8)
    return Image.fromarray(mix).convert("RGB")

def light_leak(canvas_rgb, p):
    """destello calido que entra por la derecha y cruza; p 0..1"""
    x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
    env = math.sin(math.pi * min(1, max(0, p)))
    c = 1.15 - 1.0 * p
    band = np.exp(-((x - c + (y - 0.5) * 0.18) ** 2) / 0.035) * env
    edge = np.exp(-((1 - x) ** 2) / 0.10) * env * 0.55
    k = band * 0.85 + edge
    a = np.asarray(canvas_rgb, np.float32)
    col = np.stack([255 * k, 150 * k, 40 * k], -1)
    out = a + col * (1 - a / 300) + (band[..., None] ** 2.5) * 90
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def flash(canvas_rgb, a):
    return Image.blend(canvas_rgb, Image.new("RGB", canvas_rgb.size, (255, 255, 255)), min(1, max(0, a)))

# ---------- icono globo de notificacion (como el de seguidores) ----------
def bubble(txt, ico="🏠", scale=1.0):
    f = font("ExtraBold", int(78 * scale)); tw = f.getlength(txt); e = emoji(ico, int(80 * scale))
    w = int(tw + e.width + 90 * scale); h = int(130 * scale)
    im = Image.new("RGBA", (w + 60, h + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); ds.rounded_rectangle([30, 36, 30 + w, 36 + h], int(30 * scale), fill=(0, 0, 0, 120)); sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    d.rounded_rectangle([30, 30, 30 + w, 30 + h], int(30 * scale), fill=RED)
    d.polygon([(30 + w * 0.22, 30 + h - 2), (30 + w * 0.22 + 36 * scale, 30 + h - 2), (30 + w * 0.22, 30 + h + 34 * scale)], fill=RED)
    im.alpha_composite(e, (int(30 + 28 * scale), int(30 + (h - e.height) / 2)))
    d.text((30 + 28 * scale + e.width + 20 * scale, 30 + h / 2), txt, font=f, fill=WHITE, anchor="lm")
    return im

def arrow_down(size=1.0, col=WHITE):
    s = 4; w, h = int(70 * size * s), int(100 * size * s); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([w * 0.36, 0, w * 0.64, h * 0.6], int(8 * s * size), fill=col); d.polygon([(0, h * 0.5), (w, h * 0.5), (w / 2, h)], fill=col)
    return im.resize((w // s, h // s), Image.LANCZOS)

def gray(rgb, contrast=1.2):
    a = np.asarray(ImageOps.grayscale(rgb)).astype(np.float32); a = (a - 128) * contrast + 130
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGB")

_bi = {}
def back_img(name, h=1060, focus=0.5):
    """foto a todo el ancho para poner detras de la persona: arriba, con el borde inferior fundido"""
    k = (name, h, focus)
    if k not in _bi:
        im = Image.open(os.path.join(P, "fotos", name + ".jpg")).convert("RGB")
        im = ImageOps.fit(im, (int(W * 1.1), int(h * 1.1)), Image.LANCZOS, centering=(0.5, focus)).convert("RGBA")
        a = np.ones((im.height, im.width), np.float32); y = np.linspace(0, 1, im.height)[:, None]
        a *= np.clip((1 - y) / 0.32, 0, 1) ** 1.4
        im.putalpha(Image.fromarray((a * 255).astype(np.uint8))); _bi[k] = im
    return _bi[k]

def circle_img(name, d=380, focus=(0.5, 0.4), zoom=1.0):
    im = Image.open(os.path.join(P, "fotos", name + ".jpg")).convert("RGB")
    s = min(im.size) / zoom; cx, cy = im.width * focus[0], im.height * focus[1]
    im = im.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2))).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, d * 4 - 1, d * 4 - 1], fill=255); im.putalpha(m.resize((d, d), Image.LANCZOS))
    out = Image.new("RGBA", (d + 60, d + 60), (0, 0, 0, 0)); sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([30, 40, 30 + d, 40 + d], fill=(0, 0, 0, 130)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); out.alpha_composite(im, (30, 30))
    return out
