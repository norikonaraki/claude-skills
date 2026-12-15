"""Subtítulos palabra a palabra, estilo anuncio: MAYÚSCULAS, la palabra activa dentro de una caja del color de acento
y todas las palabras sobre una misma línea base. Se activa con CAPS="caja" en conf.py (es el valor por defecto)."""
from PIL import Image, ImageDraw
from fx import font, text_img, paste_c, WHITE, W
import ui
_cw = {}
def _wimg(txt, act, size):
    k = (txt, act, size)
    if k not in _cw: _cw[k] = text_img(txt, font("S-Black", size), ui.INK if act else WHITE, shadow=not act)
    return _cw[k]
def draw_caja(cv, t, ycap, R, size=60):
    for k, ch in enumerate(R.CHUNKS):
        t0 = ch[0]["t"]; t1 = R.CHUNKS[k + 1][0]["t"] if k + 1 < len(R.CHUNKS) else ch[-1]["t"] + 0.6
        t1 = min(t1, ch[-1]["t"] + 1.0, R.sent_range(ch[-1]["sent"])[1])
        if not (t0 <= t < t1) or R.cap_hidden(t): continue
        ws = [w for w in ch if w["w"].strip(".,¿?¡!") and not R.cap_hidden(w["t"])]
        if not ws: return
        act = max(i for i, w in enumerate(ws) if w["t"] <= t + 1e-6) if any(w["t"] <= t for w in ws) else 0
        txts = [w["w"].strip(".,¿?¡!").upper() for w in ws]
        ims = [_wimg(x, False, size) for x in txts]; gap = 22
        tw = sum(i.width - 100 for i in ims) + gap * (len(ims) - 1); sc = min(1.0, 960 / tw)
        x = W / 2 - tw * sc / 2; e = ui.expo((t - t0) / 0.18); yb = ycap + 22 + 18 * (1 - e)
        for i, (txt, im) in enumerate(zip(txts, ims)):
            iw = (im.width - 100) * sc
            if i == act:
                q = ui.spring((t - ws[i]["t"]) / 0.35) if t >= ws[i]["t"] else 1.0
                bx0, bx1 = x - 14, x + iw + 14; asc = size * 0.77 * sc
                box = Image.new("RGBA", (int(bx1 - bx0) * 2 + 4, int(asc + 30) * 2 + 4), (0, 0, 0, 0))
                ImageDraw.Draw(box).rounded_rectangle([0, 0, box.width - 1, box.height - 1], 22, fill=ui.GOLD + (255,))
                box = box.resize((box.width // 2, box.height // 2), Image.LANCZOS)
                paste_c(cv, box, (bx0 + bx1) / 2, yb - asc / 2 + 2, scale=0.9 + 0.1 * q, alpha=e)
                im = _wimg(txt, True, size)
            if sc < 1: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
            paste_c(cv, im, x - 50 * sc + im.width / 2, yb - im.info.get("base", im.height * 0.6) * (1 if sc == 1 else sc) + im.height / 2, alpha=e)
            x += iw + gap * sc
        return

_cm = {}
def draw_mini(cv, t, ycap, R, size=46):
    """Subtítulos mínimos, estilo editorial (CAPS="mini"): de una a tres palabras, pequeñas, en claro, sin caja ni mayúsculas,
    centradas a la altura del pecho. Son las letras simples que acompañan a los titulares con efecto."""
    for k, ch in enumerate(R.CHUNKS):
        t0 = ch[0]["t"]; t1 = R.CHUNKS[k + 1][0]["t"] if k + 1 < len(R.CHUNKS) else ch[-1]["t"] + 0.6
        t1 = min(t1, ch[-1]["t"] + 1.0, R.sent_range(ch[-1]["sent"])[1])
        if not (t0 <= t < t1) or R.cap_hidden(t) or R.cap_hidden(t0): continue
        txt = " ".join(w["w"].strip() for w in ch).strip(" .,;:")
        if not txt: return
        if txt not in _cm: _cm[txt] = text_img(txt, font("S-Medium", size), WHITE)
        e = ui.expo((t - t0) / 0.12); paste_c(cv, _cm[txt], W / 2, ycap + 6 * (1 - e), alpha=e)
        return
