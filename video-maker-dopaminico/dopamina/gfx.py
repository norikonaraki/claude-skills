# Graficos tipo interfaz (tarjetas, listas, barras, calendario, linea de tiempo) en la linea de marca:
# fondo oscuro translucido, borde dorado fino, Satoshi + Fraunces cursiva dorada. Animaciones suaves, sin rebote.
from fx import *
SS = 2
INK = (14, 14, 14)
def _ss(w, h): return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
def _down(im): return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
def panel(w, h, r=34, fill=(12, 12, 12, 205), border=NEON + (110,)):
    pad = 40; im = _ss(w + 2 * pad, h + 2 * pad)
    sh = _ss(w + 2 * pad, h + 2 * pad); ImageDraw.Draw(sh).rounded_rectangle([pad * SS, (pad + 10) * SS, (pad + w) * SS, (pad + h + 10) * SS], r * SS, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22 * SS)))
    ImageDraw.Draw(im).rounded_rectangle([pad * SS, pad * SS, (pad + w) * SS, (pad + h) * SS], r * SS, fill=fill, outline=border, width=2 * SS)
    return _down(im)  # el panel ocupa (pad, pad) .. (pad+w, pad+h)
def check_icon(d=54, on=1.0):
    im = _ss(d, d); dr = ImageDraw.Draw(im); s = SS
    dr.ellipse([2 * s, 2 * s, (d - 2) * s, (d - 2) * s], outline=NEON + (255,), width=3 * s, fill=NEON + (int(255 * on),))
    if on > 0:
        pts = [(d * 0.28, d * 0.52), (d * 0.44, d * 0.67), (d * 0.73, d * 0.36)]
        # trazo parcial segun "on"
        L1 = math.dist(pts[0], pts[1]); L2 = math.dist(pts[1], pts[2]); L = (L1 + L2) * on
        seg = [pts[0]]
        if L <= L1: seg.append((pts[0][0] + (pts[1][0] - pts[0][0]) * L / L1, pts[0][1] + (pts[1][1] - pts[0][1]) * L / L1))
        else:
            seg.append(pts[1]); k = (L - L1) / L2; seg.append((pts[1][0] + (pts[2][0] - pts[1][0]) * k, pts[1][1] + (pts[2][1] - pts[1][1]) * k))
        dr.line([(x * s, y * s) for x, y in seg], fill=INK + (255,), width=int(5 * s), joint="curve")
    return _down(im)
def ink_w(im): return im.width - 100
def blit_left(cv, im, x, ybase, alpha=1.0, dy=0):
    """pega texto alineado a la izquierda por su tinta y sobre una linea base"""
    paste_c(cv, im, x - 50 + im.width / 2, ybase - im.info["base"] + im.height / 2 + dy, alpha=alpha)

# ---------------- movimiento ----------------
def clamp(p): return min(1.0, max(0.0, p))
def backs(p, c=1.5):
    p = clamp(p); return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def expo(p):
    p = clamp(p); return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)
def wipe(im, p, soft=40):
    """revela la imagen de izquierda a derecha"""
    if p >= 1: return im
    w = im.width; x = int((w + soft) * clamp(p)) - soft
    g = np.clip((x - np.arange(w)) / soft + 1, 0, 1)  # 1 a la izquierda del borde
    m = (np.asarray(im.getchannel("A")).astype(np.float32) * g[None, :]).astype(np.uint8)
    out = im.copy(); out.putalpha(Image.fromarray(m)); return out
_shc = {}
def shine(card, p, pad=40):
    """destello diagonal que cruza la tarjeta (solo dentro del panel)"""
    if not 0 < p < 1: return card
    w, h = card.size; band = Image.new("L", (w, h), 0); d = ImageDraw.Draw(band)
    x = -h + (w + 2 * h) * p
    d.polygon([(x, h), (x + 90, h), (x + 90 + h * 0.6, 0), (x + h * 0.6, 0)], fill=120)
    band = band.filter(ImageFilter.GaussianBlur(18))
    inside = np.zeros((h, w), np.uint8); inside[pad:h - pad, pad:w - pad] = 255
    band = Image.fromarray(np.minimum(np.asarray(band), inside))
    lay = Image.new("RGBA", (w, h), (255, 236, 190, 0)); lay.putalpha(band)
    out = card.copy(); out.alpha_composite(lay); return out
def ring(cv, cx, cy, p, r0=26, r1=70, a=1.0, col=NEON):
    if not 0 < p < 1: return
    r = r0 + (r1 - r0) * expo(p); lay = Image.new("RGBA", (int(2 * r1 + 20), int(2 * r1 + 20)), (0, 0, 0, 0)); c = r1 + 10
    ImageDraw.Draw(lay).ellipse([c - r, c - r, c + r, c + r], outline=col + (int(220 * (1 - p) * a),), width=4)
    paste_c(cv, lay, cx, cy)
def underline(cv, x0, x1, y, p, a=1.0):
    if p <= 0: return
    lay = Image.new("RGBA", (int(x1 - x0) + 20, 14), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([0, 3, (x1 - x0) * expo(p), 9], 3, fill=NEON + (int(255 * a),))
    cv.alpha_composite(lay, (int(x0), int(y)))
def pop(tl, d=0.42, s0=0.7):
    """entrada con impulso: (alpha, escala, dy)"""
    return clamp(tl / 0.1), s0 + (1 - s0) * backs(tl / d), 50 * (1 - expo(tl / d))
def keyword(cv, im, cx, ybase, tl, a=1.0, line=True):
    """palabra clave serif: barrido + subrayado dorado que se dibuja"""
    if tl <= 0: return
    w = wipe(im, tl / 0.35); paste_c(cv, w, cx, ybase - im.info["base"] + im.height / 2, alpha=a)
    if line: iw = im.width - 100; underline(cv, cx - iw / 2, cx + iw / 2, ybase + 16, (tl - 0.25) / 0.35, a)
def slide_in(cv, im, x, ybase, tl, a=1.0, d=0.3):
    if tl <= 0: return
    e = expo(tl / d); blit_left(cv, im, x - 60 * (1 - e), ybase, alpha=a * clamp(tl / 0.12))
