"""Pantallas finales del modo dopamina.
CIERRE="cta"  -> pantalla oscura con llamado a la acción (textos cta_1, cta_2, cta_3 de la ficha de marca) y chevrones hacia abajo. Pensada para anuncios.
CIERRE="logo" -> logo animado de la marca.
Un conf.py puede definir su propio endcard(tl, last) y ese manda."""
import math
from PIL import Image, ImageDraw
from fx import paste_c, text_img, font, W, H, FPS, BR, BDIR, DARK
import ui
_ec = {}
def cta(tl, last):
    if not _ec:
        _ec["a"] = ui.TS(BR["cta_1"], 84, "Black") if BR["cta_1"] else None
        b = ui.TS(BR["cta_2"], 104, "Black", ui.GOLD)
        if b.width > 1000: b = b.resize((1000, int(b.height * 1000 / b.width)), Image.LANCZOS)
        _ec["b"] = b
        _ec["c"] = ui.T(BR["cta_3"], 40, "Medium", (190, 190, 196)) if BR["cta_3"] else None
        S = 2; cw, ch = 150, 96   # chevrón fino y redondeado en el color de acento
        im = Image.new("RGBA", (cw * S, ch * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.line([(14 * S, 14 * S), (cw / 2 * S, (ch - 18) * S), ((cw - 14) * S, 14 * S)], fill=ui.GOLD + (255,), width=14 * S, joint="curve")
        for x, y in [(14, 14), (cw / 2, ch - 18), (cw - 14, 14)]: d.ellipse([(x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S], fill=ui.GOLD + (255,))
        _ec["v"] = im.resize((cw, ch), Image.LANCZOS)
    cv = Image.new("RGBA", (W, H), DARK + (255,))
    ya = 1060; yb = ya + ((ui.ink_h(_ec["a"]) if _ec["a"] else 0) + ui.ink_h(_ec["b"])) / 2 + 20
    if _ec["a"]: paste_c(cv, ui.slide_reveal(_ec["a"], (tl - 0.15) / 0.35), W / 2, ya)
    q = (tl - 0.35) / 0.4
    if q > 0:
        im, e = ui.blur_in(_ec["b"], q); paste_c(cv, im, W / 2, yb, scale=1.05 - 0.05 * e, alpha=e)
    q = ui.clamp((tl - 0.8) / 0.4)
    if q > 0 and _ec["c"]: paste_c(cv, _ec["c"], W / 2, yb + 105, alpha=q)
    for k in range(3):   # tres chevrones en cascada que bajan hacia el botón del anuncio
        ph = (tl - 0.9) * 1.3 - k * 0.22
        if ph <= 0: continue
        f = ph % 1.0; al = math.sin(math.pi * f) * min(1, ph * 3)
        paste_c(cv, _ec["v"], W / 2, 1390 + k * 70 + 26 * f, alpha=max(0, al) * (1 - 0.25 * k))
    out = cv.convert("RGB")
    if last is not None and tl < 0.6: q_ = tl / 0.6; out = Image.blend(last, out, q_ * q_ * (3 - 2 * q_))
    return out
_pl = []
def logo(tl, last):
    if not _pl:
        import logo_cierre
        u = text_img(BR["usuario"].upper(), font("S-Medium", 28), (170, 170, 170), shadow=False, track=8) if BR.get("usuario") else None
        _pl.append(logo_cierre.crear(BR, BDIR, u, W, H, FPS))
    out = _pl[0](int(round(tl * FPS)))
    if last is not None and tl < 0.33: out = Image.blend(last, out, tl / 0.33)
    return out
TAIL = {"cta": 3.2, "logo": 4.0}
def por_nombre(nombre): return {"cta": cta, "logo": logo}[nombre]
