"""Tarjetas claras tipo app, con resortes suaves y desenfoque de entrada.
Todo se dibuja a 2x y se reduce para bordes limpios. Los textos son parámetros: cada tarjeta trae un valor por defecto
neutro o tomado de la ficha de marca. GOLD es el color de acento de la marca."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fx import font, text_img, paste_c, NEON, WHITE, W, H, BR, BDIR
from gfx import clamp, expo, backs, blit_left

INK = (24, 24, 27); MUTED = (128, 128, 136); GOLD = NEON; LINE = (232, 232, 236)
GOLD_SOFT = tuple(int(255 - (255 - c) * 0.16) for c in GOLD)   # acento muy claro, para fondos de chips
MESES = "EFMAMJJASOND"
PAD = 50

def spring(p, k=6.5, w=10.0):
    """resorte: sube rapido, pasa un poco y se asienta """
    if p <= 0: return 0.0
    return 1 - math.exp(-k * p) * math.cos(w * p)

def T(txt, size, weight="Bold", col=INK, track=0):
    return text_img(txt, font("S-" + weight, size), col, shadow=False, track=track)
def TS(txt, size, weight="Black", col=WHITE):  # texto sobre video, con sombra suave
    return text_img(txt, font("S-" + weight, size), col)

def card(w, h, r=40, fill=(255, 255, 255, 246), shadow=70, outline=None):
    S = 2; im = Image.new("RGBA", ((w + 2 * PAD) * S, (h + 2 * PAD) * S), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([PAD * S, (PAD + 16) * S, (PAD + w) * S, (PAD + h + 16) * S], r * S, fill=(0, 0, 0, shadow))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26 * S)))
    ImageDraw.Draw(im).rounded_rectangle([PAD * S, PAD * S, (PAD + w) * S, (PAD + h) * S], r * S, fill=fill,
                                         outline=outline, width=2 * S if outline else 0)
    return im.resize((w + 2 * PAD, h + 2 * PAD), Image.LANCZOS)

def hi(w, h):  # lienzo 2x para dibujar formas
    return Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
def lo(im): return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

# ---------- entradas ----------
def blur_in(im, p):
    """entra desenfocado y se enfoca (Blurry Text)"""
    e = expo(p)
    if e >= 1: return im, 1.0
    r = 14 * (1 - e)
    return (im.filter(ImageFilter.GaussianBlur(r)) if r > 0.4 else im), e

def slide_reveal(im, p, dist=0.75):
    """el texto sube desde una mascara invisible (Sliding Text Reveal)"""
    e = expo(p)
    if e >= 1: return im
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); dy = int(im.height * dist * (1 - e))
    out.alpha_composite(im.crop((0, 0, im.width, im.height - dy)), (0, dy)); return out

def place(cv, im, cx, cy, p, mode="spring", a=1.0):
    """entrada de tarjeta: escala con resorte desde 0.85 + subida suave"""
    if p <= 0: return
    s = spring(p / 0.55); sc = 0.86 + 0.14 * s; dy = 40 * (1 - expo(p / 0.4))
    paste_c(cv, im, cx, cy + dy, scale=sc, alpha=a * clamp(p / 0.12))

# ---------- iconos ----------
def ico_search(d, x, y, s, col):
    d.ellipse([x, y, x + s * 0.72, y + s * 0.72], outline=col, width=int(s * 0.11))
    d.line([x + s * 0.62, y + s * 0.62, x + s, y + s], fill=col, width=int(s * 0.12))
def ico_house(d, x, y, s, col, wdt=None):
    wdt = wdt or max(2, int(s * 0.1))
    d.line([(x, y + s * 0.48), (x + s / 2, y + s * 0.06), (x + s, y + s * 0.48)], fill=col, width=wdt, joint="curve")
    d.rectangle([x + s * 0.17, y + s * 0.45, x + s * 0.83, y + s * 0.95], outline=col, width=wdt)
def ico_check(d, cx, cy, s, col, wdt):
    d.line([(cx - s * 0.42, cy), (cx - s * 0.1, cy + s * 0.3), (cx + s * 0.45, cy - s * 0.32)], fill=col, width=wdt, joint="curve")

# ---------- componentes ----------
def search_bar(txt, caret, w=880, h=118, vacio="Buscar"):
    im = card(w, h, r=h // 2); g = hi(w + 2 * PAD, h + 2 * PAD); d = ImageDraw.Draw(g)
    ico_search(d, (PAD + 40) * 2, (PAD + h / 2 - 20) * 2, 40 * 2, MUTED); im.alpha_composite(lo(g))
    x = PAD + 110
    if txt:
        t = T(txt, 44, "Medium"); blit_left(im, t, x, PAD + h / 2 + 16); x += t.width - 100 + 4
    else:
        t = T(vacio, 44, "Medium", (178, 178, 184)); blit_left(im, t, x, PAD + h / 2 + 16)
    if caret: ImageDraw.Draw(im).rounded_rectangle([x + 2, PAD + h / 2 - 28, x + 7, PAD + h / 2 + 28], 3, fill=GOLD + (255,))
    return im

RED_X = (229, 57, 53); GREEN_OK = (52, 199, 89)
def notification(app, title, body, when="ahora", w=900, icon="house", check_p=1.0, icon_sc=1.0):
    h = 178; im = card(w, h, r=42, fill=(255, 255, 255, 238)); g = hi(w + 2 * PAD, h + 2 * PAD); d = ImageDraw.Draw(g)
    ix, iy, isz = (PAD + 32) * 2, (PAD + 30) * 2, 64 * 2
    col = {"house": GOLD, "x": RED_X, "check": GREEN_OK}[icon]
    if icon_sc != 1.0:
        c0x, c0y = ix + isz / 2, iy + isz / 2; isz = isz * icon_sc; ix, iy = c0x - isz / 2, c0y - isz / 2
    d.rounded_rectangle([ix, iy, ix + isz, iy + isz], 30 * icon_sc, fill=col + (255,))
    if icon == "check" and check_p < 1.0:
        if check_p > 0:
            cx, cy, s_ = ix + isz / 2, iy + isz / 2 + 2, isz * 0.5
            P = [(cx - s_ * 0.42, cy), (cx - s_ * 0.1, cy + s_ * 0.3), (cx + s_ * 0.45, cy - s_ * 0.32)]
            L1 = math.dist(P[0], P[1]); L2 = math.dist(P[1], P[2]); L = (L1 + L2) * check_p
            if L <= L1: pts = [P[0], (P[0][0] + (P[1][0] - P[0][0]) * L / L1, P[0][1] + (P[1][1] - P[0][1]) * L / L1)]
            else:
                f = (L - L1) / L2; pts = [P[0], P[1], (P[1][0] + (P[2][0] - P[1][0]) * f, P[1][1] + (P[2][1] - P[1][1]) * f)]
            d.line(pts, fill=(255, 255, 255, 255), width=14, joint="curve")
    elif icon == "house": ico_house(d, ix + 30, iy + 28, isz - 60, (255, 255, 255, 255), 8)
    elif icon == "check": ico_check(d, ix + isz / 2, iy + isz / 2 + 2, isz * 0.5, (255, 255, 255, 255), 14)
    else:
        k = isz * 0.24; cx, cy = ix + isz / 2, iy + isz / 2
        d.line([cx - k, cy - k, cx + k, cy + k], fill=(255, 255, 255, 255), width=14); d.line([cx - k, cy + k, cx + k, cy - k], fill=(255, 255, 255, 255), width=14)
    im.alpha_composite(lo(g))
    blit_left(im, T(app.upper(), 26, "Bold", MUTED, track=2), PAD + 116, PAD + 52)
    tw = T(when, 26, "Medium", MUTED); blit_left(im, tw, PAD + w - 36 - (tw.width - 100), PAD + 52)
    blit_left(im, T(title, 36, "Bold"), PAD + 116, PAD + 104)
    blit_left(im, T(body, 33, "Medium", (70, 70, 76)), PAD + 116, PAD + 148)
    return im

def toggle(p, w=118, h=68):
    g = hi(w, h); d = ImageDraw.Draw(g); e = clamp(p)
    bg = tuple(int(220 + (GOLD[i] - 220) * e) for i in range(3))
    d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], h, fill=bg + (255,))
    k = 6 * 2; r = h * 2 - 2 * k; x = k + (w * 2 - 2 * k - r) * spring(p / 0.6) if p > 0 else k
    d.ellipse([x, k, x + r, k + r], fill=(255, 255, 255, 255))
    return lo(g)

def checklist(rows, tl, w=900):
    """filas con interruptor que se enciende cuando se nombra"""
    rh = 118; h = len(rows) * rh + 30; im = card(w, h); d = ImageDraw.Draw(im)
    for k, (lab, ton) in enumerate(rows):
        y = PAD + 15 + k * rh
        if k: d.line([PAD + 36, y, PAD + w - 36, y], fill=LINE + (255,), width=2)
        blit_left(im, T(lab, 40, "Bold"), PAD + 40, y + rh / 2 + 14)
        tg = toggle((tl - ton) / 0.35); im.alpha_composite(tg, (int(PAD + w - 40 - tg.width), int(y + rh / 2 - tg.height / 2)))
    return im

def vslider(level, label, sub, col=WHITE, w=210, h=430):
    """barra vertical tipo centro de control (cristal oscuro, relleno claro)"""
    g = hi(w, h); d = ImageDraw.Draw(g)
    d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 70, fill=(28, 28, 30, 165))
    fh = int((h * 2) * clamp(level))
    if fh > 4:
        m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 70, fill=255)
        f = Image.new("RGBA", g.size, (0, 0, 0, 0)); ImageDraw.Draw(f).rectangle([0, h * 2 - fh, w * 2, h * 2], fill=col + (255,))
        f.putalpha(Image.fromarray(np.minimum(np.asarray(f.getchannel("A")), np.asarray(m)))); g.alpha_composite(f)
    out = Image.new("RGBA", (w + 200, h + 190), (0, 0, 0, 0)); out.alpha_composite(lo(g), (100, 0))
    l1 = TS(label, 38, "Black"); l2 = TS(sub, 30, "Bold")
    paste_c(out, l1, out.width / 2, h + 52); paste_c(out, l2, out.width / 2, h + 100)
    return out

def progress_ring(frac, pct_txt, label, w=440, h=450):
    im = card(w, h); g = hi(w + 2 * PAD, h + 2 * PAD); d = ImageDraw.Draw(g)
    cx, cy, r, th = (PAD + w / 2) * 2, (PAD + 185) * 2, 135 * 2, 28 * 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LINE + (255,), width=th)
    if frac > 0.003: d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=GOLD + (255,), width=th)
    im.alpha_composite(lo(g))
    n = T(pct_txt, 88, "Black"); paste_c(im, n, PAD + w / 2, PAD + 185)
    paste_c(im, T(label, 32, "Bold", MUTED), PAD + w / 2, PAD + 395)
    return im

def compare(p, w=900, h=330, a=("ANTES", 1.0, "100%"), b=("DESPUÉS", 0.5, "50%")):
    """antes / después con manija que barre. a y b = (etiqueta, fracción de la barra, texto de la cifra)"""
    A = card(w, h, fill=GOLD + (255,)); B = card(w, h)
    for im, (lab, frac, cifra), col, bar in ((A, a, INK, (24, 24, 27, 255)), (B, b, INK, GOLD + (255,))):
        blit_left(im, T(lab, 34, "Black", col, track=2), PAD + 50, PAD + 90)
        dd = ImageDraw.Draw(im); bw = (w - 100) * frac
        dd.rounded_rectangle([PAD + 50, PAD + 150, PAD + 50 + w - 100, PAD + 200], 25, fill=(0, 0, 0, 28))
        dd.rounded_rectangle([PAD + 50, PAD + 150, PAD + 50 + bw, PAD + 200], 25, fill=bar)
        blit_left(im, T(cifra, 44, "Black", col), PAD + 50, PAD + 278)
    x = PAD + w * (1 - expo(p) * 1.0)  # la manija va de derecha a izquierda: aparece B
    out = A.copy(); m = np.zeros((out.height, out.width), np.uint8); m[:, int(x):] = 255
    Bm = B.copy(); Bm.putalpha(Image.fromarray(np.minimum(np.asarray(B.getchannel("A")), m))); out.alpha_composite(Bm)
    if 0 < p < 1.2:
        d = ImageDraw.Draw(out); d.line([x, PAD - 14, x, PAD + h + 14], fill=(255, 255, 255, 255), width=5)
        d.ellipse([x - 30, PAD + h / 2 - 30, x + 30, PAD + h / 2 + 30], fill=(255, 255, 255, 255), outline=LINE + (255,), width=2)
        d.polygon([(x - 8, PAD + h / 2), (x - 18, PAD + h / 2 - 9), (x - 18, PAD + h / 2 + 9)], fill=INK + (255,))
        d.polygon([(x + 8, PAD + h / 2), (x + 18, PAD + h / 2 - 9), (x + 18, PAD + h / 2 + 9)], fill=INK + (255,))
    return out

def skyline(tl, alt, w=900, h=520, titulo="Mes a mes", sub="", letras=MESES):
    """gráfica de barras que crece en ola. alt = alturas de 0 a 1, una por barra"""
    im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 42, "Black"), PAD + 44, PAD + 76)
    if sub: blit_left(im, T(sub, 30, "Medium", MUTED), PAD + 44, PAD + 120)
    n = len(alt); gap = 16; bw = (w - 88 - gap * (n - 1)) / n; base = PAD + h - 70; BH = 270
    for k, a_ in enumerate(alt):
        q = (tl - 0.25 - k * 0.05) / 0.5; x = PAD + 44 + k * (bw + gap)
        hh = BH * a_ * spring(q) if q > 0 else 0
        d.rounded_rectangle([x, base - 2, x + bw, base], 2, fill=LINE + (255,))
        if hh > 3:
            shade = GOLD if k == n - 1 else tuple(int(GOLD[i] * 0.55 + 255 * 0.45) for i in range(3))
            d.rounded_rectangle([x, base - hh, x + bw, base], 10, fill=shade + (255,))
        paste_c(im, T(letras[k % len(letras)], 24, "Bold", MUTED), x + bw / 2, base + 30)
    return im

_logo = {}
def _iso(size):
    if "iso" not in _logo: _logo["iso"] = Image.open(os.path.join(BDIR, BR["isotipo"])).convert("RGBA")
    return _logo["iso"].resize((size, size), Image.LANCZOS)

def profile(tl, chips, w=900, h=330, nombre=None, rol=None):
    """tarjeta de perfil apilada con el isotipo de la marca. chips = [(t_aparece, texto)], hasta dos"""
    nombre = nombre or BR["nombre"].title(); rol = rol if rol is not None else BR["rol"].capitalize()
    out = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD + 60), (0, 0, 0, 0))
    for k, (dy, sc, a_) in enumerate(((44, 0.88, 120), (22, 0.94, 180))):  # tarjetas fantasma detras
        g = card(int(w * sc), h, fill=(255, 255, 255, a_), shadow=30); paste_c(out, g, out.width / 2, PAD + h / 2 + dy + 30 * expo(tl / 0.5))
    c = card(w, h); d = ImageDraw.Draw(c); g = hi(w + 2 * PAD, h + 2 * PAD); dg = ImageDraw.Draw(g)
    ax, ay, ar = (PAD + 50) * 2, (PAD + 48) * 2, 120 * 2
    dg.ellipse([ax, ay, ax + ar, ay + ar], fill=INK + (255,)); c.alpha_composite(lo(g))
    paste_c(c, _iso(84), PAD + 110, PAD + 108)
    blit_left(c, T(nombre, 58, "Black"), PAD + 200, PAD + 108)
    if rol: blit_left(c, T(rol, 30, "Medium", MUTED), PAD + 202, PAD + 152)
    x0 = PAD + 50
    for rr, txt in chips:
        q = tl - rr; t = T(txt, 32, "Bold"); pw = t.width - 100 + 56; ph = 70
        if q <= 0: x0 += pw + 24; continue
        chip = Image.new("RGBA", (pw * 2, ph * 2), (0, 0, 0, 0)); ImageDraw.Draw(chip).rounded_rectangle([0, 0, pw * 2 - 1, ph * 2 - 1], ph, fill=GOLD_SOFT + (255,), outline=GOLD + (255,), width=4)
        chip = lo(chip); blit_left(chip, t, 28, ph / 2 + 12)
        s = 0.6 + 0.4 * spring(q / 0.5); paste_c(c, chip, x0 + pw / 2, PAD + 250, scale=s, alpha=clamp(q / 0.1)); x0 += pw + 24
    out.alpha_composite(c, (0, 0)); return out

def glow_button(txt, glow, pressed=0.0, w=660, h=132):
    S = 2; pad = 90; im = Image.new("RGBA", ((w + 2 * pad) * S, (h + 2 * pad) * S), (0, 0, 0, 0))
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([pad * S, pad * S, (pad + w) * S, (pad + h) * S], h * S, fill=GOLD + (int(255 * glow),))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(34 * S)))
    fill = tuple(int(255 + (GOLD[i] - 255) * pressed) for i in range(3))
    ImageDraw.Draw(im).rounded_rectangle([pad * S, pad * S, (pad + w) * S, (pad + h) * S], h * S, fill=fill + (255,), outline=GOLD + (255,), width=4 * S)
    im = im.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS)
    t = T(txt, 50, "Black"); paste_c(im, t, im.width / 2, im.height / 2 - 2)
    return im

def cursor():
    cur = Image.new("RGBA", (240, 300), (0, 0, 0, 0)); pts = [(20, 20), (20, 236), (76, 184), (112, 268), (150, 252), (116, 170), (196, 170)]
    ImageDraw.Draw(cur).polygon(pts, fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=10); return cur.resize((60, 75), Image.LANCZOS)

def ticker(words, off, h=128, col_bg=(16, 16, 18)):
    """franja que corre con flechas en el color de acento"""
    band = Image.new("RGBA", (W, h), col_bg + (235,))
    parts = []
    for wd in words: parts += [T(wd, 58, "Black", WHITE), T("→", 58, "Black", GOLD)]
    seg = sum(p.width - 100 + 34 for p in parts); x = -(off % seg)
    while x < W:
        for p in parts:
            blit_left(band, p, x, h / 2 + 21); x += p.width - 100 + 34
    return band

def whip(img, k, strength=160):
    """barrido con desenfoque de movimiento (transicion)"""
    s = math.sin(math.pi * clamp(k))
    if s < 0.02: return img
    a = np.asarray(img, np.float32); n = max(1, int(70 * s * min(1, strength / 160)))
    c = np.cumsum(np.pad(a, ((0, 0), (n, n), (0, 0)), mode="edge"), axis=1)
    b = (c[:, 2 * n:] - c[:, :-2 * n]) / (2 * n)
    b = b[:, :W]; sh = int(strength * s * (1 if k < 0.5 else -1))
    if sh > 0: b = np.concatenate([np.repeat(b[:, :1], sh, axis=1), b[:, :-sh]], axis=1)   # sin franja en el borde
    elif sh < 0: b = np.concatenate([b[:, -sh:], np.repeat(b[:, -1:], -sh, axis=1)], axis=1)
    return Image.fromarray(b.clip(0, 255).astype(np.uint8))

def ink_h(im):
    """alto real de la tinta (sin el margen de la sombra)"""
    b = im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    return (b[3] - b[1]) if b else im.height

def rent_months(tl, w=860, h=230, titulo="Pago mensual", sub="Mes a mes", letras=MESES):
    """los 12 meses se van marcando uno tras otro (algo que se repite cada mes)"""
    im = card(w, h, r=36); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 40, "Black"), PAD + 40, PAD + 64)
    if sub: blit_left(im, T(sub, 28, "Medium", MUTED), PAD + 40, PAD + 104)
    n = 12; gap = 10; cw = (w - 80 - gap * (n - 1)) / n; y0 = PAD + 132; ch = 58
    for k in range(n):
        x = PAD + 40 + k * (cw + gap); q = (tl - 0.12 - k * 0.055) / 0.15
        on = clamp(q)
        fill = tuple(int(LINE[i] + (GOLD[i] - LINE[i]) * on) for i in range(3))
        d.rounded_rectangle([x, y0, x + cw, y0 + ch], 12, fill=fill + (255,))
        paste_c(im, T(letras[k % len(letras)], 24, "Black", WHITE if on > 0.5 else MUTED), x + cw / 2, y0 + ch / 2 + 2)
    return im

def glow_ring(w, h, p, col=GREEN_OK, r=42):
    """aro de luz que sale de la tarjeta y se desvanece (pulso de 'aprobado')"""
    e = expo(p); grow = 46 * e; al = int(200 * (1 - p) ** 1.5)
    if al <= 2: return None
    S = 2; ww, hh = int(w + 2 * grow + 80), int(h + 2 * grow + 80)
    im = Image.new("RGBA", (ww * S, hh * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40 * S, 40 * S, (ww - 40) * S, (hh - 40) * S], int((r + grow) * S), outline=col + (al,), width=int(6 * S))
    im = im.filter(ImageFilter.GaussianBlur(5 * S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40 * S, 40 * S, (ww - 40) * S, (hh - 40) * S], int((r + grow) * S), outline=col + (al,), width=int(3 * S))
    return im.resize((ww, hh), Image.LANCZOS)


# ================= más tarjetas =================
def person_icon(s, col, a=255):
    """silueta simple: cabeza + hombros (dibujada a 2x)"""
    g = Image.new("RGBA", (s * 2, int(s * 2.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); S = s * 2
    d.ellipse([S * 0.3, 0, S * 0.7, S * 0.4], fill=col + (a,))
    d.rounded_rectangle([S * 0.08, S * 0.5, S * 0.92, S * 1.15], int(S * 0.36), fill=col + (a,))
    return lo(g)

def people_row(tl, lit, n=10, s=72, gap=18):
    """n personas; en el segundo 'lit' la primera se enciende en el color de acento y las demás se apagan ("1 de cada n")"""
    w = n * s + (n - 1) * gap; out = Image.new("RGBA", (w + 60, int(s * 1.25) + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    q = tl - lit
    for k in range(n):
        e = spring((tl - k * 0.04) / 0.5)
        if e <= 0: continue
        on = k == 0 and q > 0
        col = GOLD if on else WHITE
        a = 255 if (k == 0 or q <= 0) else int(255 - 150 * clamp(q / 0.3))
        ic = person_icon(s, col, a)
        sc = 0.5 + 0.5 * e
        if on: sc *= 1 + 0.25 * math.sin(math.pi * clamp(q / 0.35))
        x = 30 + k * (s + gap) + s / 2; y = 30 + s * 0.62
        paste_c(sh, person_icon(s, (0, 0, 0), int(a * 0.5)), x, y + 6, scale=sc)
        paste_c(out, ic, x, y, scale=sc)
    sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(out); return sh

def req_card(tl, rows, w=900, titulo="REQUISITOS"):
    """lista de requisitos: las filas están desde el inicio en gris y cada una se enciende con su check cuando se nombra.
    rows = [(texto o función(tl_local)->str, t_on)]"""
    rh = 122; head = 92; h = head + len(rows) * rh + 14; im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 28, "Black", MUTED, track=3), PAD + 44, PAD + 62)
    for k, (txt, ton) in enumerate(rows):
        y = PAD + head + k * rh; q = tl - ton; on = clamp(q / 0.25)
        d.line([PAD + 40, y, PAD + w - 40, y], fill=LINE + (255,), width=2)
        cy = y + rh / 2; cx = PAD + 40 + 34
        g = hi(w + 2 * PAD, h + 2 * PAD); dg = ImageDraw.Draw(g); r = 34 * 2
        if on <= 0: dg.ellipse([cx * 2 - r, cy * 2 - r, cx * 2 + r, cy * 2 + r], outline=LINE + (255,), width=6)
        else:
            rr = r * (0.7 + 0.3 * spring(q / 0.4)); dg.ellipse([cx * 2 - rr, cy * 2 - rr, cx * 2 + rr, cy * 2 + rr], fill=GOLD + (255,))
            cp = clamp((q - 0.1) / 0.25)
            if cp > 0:
                s_ = rr * 1.0; P = [(cx * 2 - s_ * 0.42, cy * 2 + 2), (cx * 2 - s_ * 0.1, cy * 2 + s_ * 0.32), (cx * 2 + s_ * 0.45, cy * 2 - s_ * 0.3)]
                L1 = math.dist(P[0], P[1]); L2 = math.dist(P[1], P[2]); L = (L1 + L2) * cp
                if L <= L1: pts = [P[0], (P[0][0] + (P[1][0] - P[0][0]) * L / L1, P[0][1] + (P[1][1] - P[0][1]) * L / L1)]
                else:
                    f = (L - L1) / L2; pts = [P[0], P[1], (P[1][0] + (P[2][0] - P[1][0]) * f, P[1][1] + (P[2][1] - P[1][1]) * f)]
                dg.line(pts, fill=(255, 255, 255, 255), width=12, joint="curve")
        im.alpha_composite(lo(g))
        col = tuple(int(178 + (INK[i] - 178) * on) for i in range(3))
        blit_left(im, T(txt(q) if callable(txt) else txt, 42, "Bold", col), PAD + 40 + 92, cy + 15)
    return im

def stats_card(tl, items, w=900, h=360, nombre=None, rol=None):
    """nombre de la marca + dos datos que aparecen cuando se dicen. items = [(t_on, cifra, unidad, etiqueta), (…)]
    Ejemplo: [(1.2, "18", "años", "De experiencia"), (2.6, "300", "clientes", "Atendidos")]. Las cifras entran completas, sin contar desde cero."""
    nombre = nombre or BR["nombre"].title(); rol = rol if rol is not None else BR["rol"].capitalize()
    im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(nombre, 54, "Black"), PAD + 48, PAD + 92)
    if rol: blit_left(im, T(rol, 30, "Medium", MUTED), PAD + 50, PAD + 136)
    d.line([PAD + 48, PAD + 172, PAD + w - 48, PAD + 172], fill=LINE + (255,), width=2)
    d.line([PAD + w / 2, PAD + 200, PAD + w / 2, PAD + h - 30], fill=LINE + (255,), width=2)
    for k, (rr, n, uni, lab) in enumerate(items[:2]):
        x0 = PAD + 48 + k * (w / 2); q = tl - rr
        if q <= 0:
            blit_left(im, T(lab, 28, "Medium", MUTED), x0, PAD + 180 + 152); continue
        col_im = Image.new("RGBA", (int(w / 2), 200), (0, 0, 0, 0))
        num = T(str(n), 96, "Black", GOLD); blit_left(col_im, num, 0, 110)
        blit_left(col_im, T(uni, 34, "Bold", INK), num.width - 100 + 14, 110)
        blit_left(col_im, T(lab, 28, "Medium", MUTED), 0, 152)
        e = expo(q / 0.35); col_im.putalpha(col_im.getchannel("A").point(lambda v, e=e: int(v * e)))
        if e < 1: col_im = col_im.filter(ImageFilter.GaussianBlur(8 * (1 - e)))
        im.alpha_composite(col_im, (int(x0), int(PAD + 180 + 24 * (1 - e))))
    return im

def limit_card(tl, t_bar, w=900, h=330, titulo="Tu plan", sub="", marca="Hasta aquí llegas", frac=0.78):
    """barra que se llena hasta un tope y lo marca con una etiqueta (sin cifras: no sugiere datos que nadie dijo)"""
    im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 50, "Black"), PAD + 48, PAD + 88)
    if sub: blit_left(im, T(sub, 30, "Medium", MUTED), PAD + 48, PAD + 132)
    x0, x1, y = PAD + 48, PAD + w - 48, PAD + 205
    d.rounded_rectangle([x0, y, x1, y + 34], 17, fill=(238, 238, 242, 255))
    q = tl - t_bar; f = frac * spring(q / 0.9) if q > 0 else 0
    if f > 0.02: d.rounded_rectangle([x0, y, x0 + (x1 - x0) * f, y + 34], 17, fill=GOLD + (255,))
    if q > 0.5:
        mx = x0 + (x1 - x0) * frac; a = clamp((q - 0.5) / 0.2)
        d.line([mx, y - 16, mx, y + 50], fill=INK + (int(255 * a),), width=4)
        t = T(marca, 30, "Bold", INK); t.putalpha(t.getchannel("A").point(lambda v: int(v * a)))
        blit_left(im, t, x0, y + 100)
    return im

def options_card(tl, t_fit, w=900, h=420, titulo="Las que encajan", encaja=(True, False, True), icono=None):
    """tres opciones: en t_fit las que no encajan se apagan y las que encajan se marcan con check.
    icono = función(draw, x, y, tamaño, color, grosor); por defecto una casa"""
    icono = icono or ico_house
    im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 44, "Black"), PAD + 44, PAD + 80)
    gap = 26; tw = (w - 88 - 2 * gap) / 3; th = 250; y0 = PAD + 124
    q = tl - t_fit
    for k in range(3):
        e = spring((tl - 0.1 - k * 0.12) / 0.5)
        if e <= 0: continue
        fit = bool(encaja[k]); x = PAD + 44 + k * (tw + gap)
        dim = clamp(q / 0.3) if (q > 0 and not fit) else 0.0
        hi_ = clamp(q / 0.3) if (q > 0 and fit) else 0.0
        tile = Image.new("RGBA", (int(tw) * 2, th * 2), (0, 0, 0, 0)); dt = ImageDraw.Draw(tile)
        base = (246, 246, 248)
        dt.rounded_rectangle([0, 0, tw * 2 - 1, th * 2 - 1], 40, fill=base + (255,),
                             outline=(GOLD if hi_ > 0 else LINE) + (255,), width=int(4 + 4 * hi_))
        icono(dt, tw - 70, 60, 140, (GOLD if hi_ > 0 else (150, 150, 158)) + (255,), 12)
        for j, ww in enumerate((0.7, 0.45)):
            dt.rounded_rectangle([40, 280 + j * 50, 40 + (tw * 2 - 80) * ww, 300 + j * 50], 10, fill=(222, 222, 228, 255))
        if hi_ > 0:
            cx, cy, r = tw * 2 - 56, 56, 36 * (0.6 + 0.4 * spring(q / 0.4))
            dt.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (255,)); ico_check(dt, cx, cy + 2, r * 1.1, (255, 255, 255, 255), 9)
        tile = lo(tile)
        if dim > 0: tile.putalpha(tile.getchannel("A").point(lambda v: int(v * (1 - 0.65 * dim))))
        paste_c(im, tile, x + tw / 2, y0 + th / 2 + 30 * (1 - e), scale=0.9 + 0.1 * e)
    return im

def call_card(tl, t_chk, w=900, h=300, etiqueta="VIDEOLLAMADA", titulo=None, fila="Revisamos tu caso"):
    """videollamada con la marca: isotipo que late y una fila que se marca en t_chk"""
    titulo = titulo or ("Tú y " + BR["nombre_corto"])
    im = card(w, h); d = ImageDraw.Draw(im); g = hi(w + 2 * PAD, h + 2 * PAD); dg = ImageDraw.Draw(g)
    vx, vy, vw, vh = PAD + 40, PAD + 40, 220, h - 80
    dg.rounded_rectangle([vx * 2, vy * 2, (vx + vw) * 2, (vy + vh) * 2], 44, fill=(28, 28, 32, 255))
    pr = 70 * 2 * (1 + 0.06 * math.sin(tl * 6)); cx, cy = (vx + vw / 2) * 2, (vy + vh / 2) * 2
    ring = 1 - ((tl * 0.9) % 1.0)
    rr = pr + (1 - ring) * 50
    dg.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=GOLD + (int(200 * ring),), width=6)
    im.alpha_composite(lo(g))
    ls = int(140 * (1 + 0.04 * math.sin(tl * 6))); paste_c(im, _iso(ls), vx + vw / 2, vy + vh / 2)
    tx = vx + vw + 40
    blit_left(im, T(etiqueta, 26, "Black", MUTED, track=2), tx, PAD + 84)
    blit_left(im, T(titulo, 50, "Black"), tx, PAD + 146)
    q = tl - t_chk; on = clamp(q / 0.25)
    g2 = hi(w + 2 * PAD, h + 2 * PAD); d2 = ImageDraw.Draw(g2); ccx, ccy, r = (tx + 26) * 2, (PAD + 214) * 2, 26 * 2
    if on > 0:
        r2 = r * (0.7 + 0.3 * spring(q / 0.4)); d2.ellipse([ccx - r2, ccy - r2, ccx + r2, ccy + r2], fill=GOLD + (255,)); ico_check(d2, ccx, ccy + 2, r2 * 1.1, (255, 255, 255, 255), 10)
    else: d2.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], outline=LINE + (255,), width=6)
    im.alpha_composite(lo(g2))
    col = tuple(int(178 + (INK[i] - 178) * on) for i in range(3))
    blit_left(im, T(fila, 36, "Bold", col), tx + 70, PAD + 227)
    return im

def bank_card(tl, t_in, w=900, h=560, titulo="Extracto bancario", sub="Movimientos de tu cuenta", rows=None, pie="Lo que realmente entra"):
    """lista de movimientos que entran uno a uno; en t_in las entradas se marcan en verde (sin cifras inventadas).
    rows = [(texto, es_entrada)], hasta cuatro"""
    im = card(w, h); d = ImageDraw.Draw(im)
    blit_left(im, T(titulo, 50, "Black"), PAD + 48, PAD + 88)
    if sub: blit_left(im, T(sub, 30, "Medium", MUTED), PAD + 48, PAD + 132)
    rows = rows or [("Depósito", True), ("Pago", False), ("Depósito", True), ("Depósito", True)]
    q = tl - t_in; g = clamp(q / 0.35) if q > 0 else 0.0
    y0 = PAD + 178; rh = 74
    for k, (lab, dep) in enumerate(rows):
        e = spring((tl - 0.15 - k * 0.12) / 0.45)
        if e <= 0: continue
        S2 = 2; rw = w - 96
        row = Image.new("RGBA", (rw * S2, (rh - 12) * S2), (0, 0, 0, 0)); dr = ImageDraw.Draw(row)
        on = g if dep else 0.0
        bgc = (int(246 - 14 * on), int(246 - 2 * on), int(248 - 12 * on))
        dr.rounded_rectangle([0, 0, rw * S2 - 1, (rh - 12) * S2 - 1], 24, fill=bgc + (255,))
        cx, cy, r = 52, (rh - 12), 30
        col = GREEN_OK if (dep and on > 0) else (150, 150, 158)
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (255,), width=6)
        # flecha: entra (abajo) o sale (arriba)
        if dep: dr.line([cx, cy - 15, cx, cy + 13], fill=col + (255,), width=6); dr.line([cx - 11, cy + 2, cx, cy + 14, cx + 11, cy + 2], fill=col + (255,), width=6, joint="curve")
        else: dr.line([cx, cy + 15, cx, cy - 13], fill=col + (255,), width=6); dr.line([cx - 11, cy - 2, cx, cy - 14, cx + 11, cy - 2], fill=col + (255,), width=6, joint="curve")
        bw = (0.22 if dep else 0.16) * rw * S2
        dr.rounded_rectangle([rw * S2 - 40 - bw, cy - 11, rw * S2 - 40, cy + 11], 11, fill=((GREEN_OK if on > 0 else (205, 205, 212)) + (int(255 * (0.55 + 0.45 * on)) if on > 0 else 255,)))
        row = lo(row)
        t = T(lab, 32, "Bold", INK); row.alpha_composite(t, (66, int((rh - 12) / 2 - t.height / 2)))
        paste_c(im, row, PAD + 48 + rw / 2, y0 + k * rh + (rh - 12) / 2 + 26 * (1 - e), scale=0.96 + 0.04 * e)
    if g > 0 and pie:
        t = T(pie, 32, "Bold", GREEN_OK); t.putalpha(t.getchannel("A").point(lambda v: int(v * g)))
        blit_left(im, t, PAD + 48, y0 + 4 * rh + 34)
    return im

# nombres anteriores, para confs escritos con ellos
loan_card = limit_card; houses_card = options_card
