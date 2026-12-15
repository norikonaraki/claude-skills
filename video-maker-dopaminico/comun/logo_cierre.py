"""Cierre con logo animado, para los dos modos.
El logo apilado (PNG transparente) se parte en bandas: la primera es el símbolo y las demás son líneas de texto.
El símbolo se dibuja con un barrido de reloj, la primera línea entra de izquierda a derecha y las demás suben."""
import os, numpy as np
from PIL import Image
def _ease(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def _alpha(im, a):
    o = im.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); return o
def crear(BR, BDIR, usuario_img=None, W=1080, H=1920, FPS=30):
    """Devuelve plate(q): el fotograma q del cierre. usuario_img es la imagen RGBA del usuario de redes, opcional."""
    BG = tuple(BR["oscuro"])
    L = Image.open(os.path.join(BDIR, BR["logo"])).convert("RGBA"); a = np.array(L)[:, :, 3]
    rows = np.where(a.max(1) > 8)[0]; bands = []; s0 = p0 = rows[0]
    for r in rows[1:]:
        if r - p0 > max(12, L.height * 0.02): bands.append((s0, p0)); s0 = r
        p0 = r
    bands.append((s0, p0)); cols = np.where(a.max(0) > 8)[0]; sc = 800 / (cols[-1] - cols[0] + 1); B = []
    for r0, r1 in bands:
        cc = np.where(a[r0:r1 + 1].max(0) > 8)[0]; im = L.crop((cc[0], r0, cc[-1] + 1, r1 + 1))
        B.append(im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS))
    G = [round((bands[k + 1][0] - bands[k][1]) * sc) for k in range(len(bands) - 1)]
    ISO, TXT = B[0], B[1:]
    TOT = sum(b.height for b in B) + sum(G)
    if TOT > H * 0.6:   # logo muy alto: se reduce todo para que quepa
        k = H * 0.6 / TOT; B = [b.resize((max(1, round(b.width * k)), max(1, round(b.height * k))), Image.LANCZOS) for b in B]; G = [round(g * k) for g in G]
        ISO, TXT = B[0], B[1:]; TOT = sum(b.height for b in B) + sum(G)
    IY = int(H * 0.47 - TOT / 2)
    ia = np.array(ISO).astype(np.float32); h, w = ia.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    ang = (np.arctan2(-(yy - h / 2), xx - w / 2) + 0.06) % (2 * np.pi)
    def plate(q):
        t = q / FPS; c = Image.new("RGBA", (W, H), BG + (255,))
        p = _ease((t - 0.25) / 1.0)
        if p > 0:
            m = np.clip((p * 2 * np.pi * 1.04 - ang) / 0.10, 0, 1); arr = ia.copy(); arr[:, :, 3] *= m
            s = (t - 2.0) / 0.8
            if 0 < s < 1:   # brillo que cruza el símbolo
                d = (xx + yy * 0.6) / (w + h * 0.6); g = np.exp(-((d - (s * 1.4 - 0.2)) / 0.09) ** 2) * 0.42
                arr[:, :, :3] = arr[:, :, :3] + (255 - arr[:, :, :3]) * g[:, :, None]
            iso = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA"); z = 0.94 + 0.06 * _ease((t - 0.25) / 1.3)
            if z < 0.999: iso = iso.resize((round(w * z), round(h * z)), Image.BICUBIC)
            c.alpha_composite(iso, ((W - iso.width) // 2, IY + (h - iso.height) // 2))
        y = IY + ISO.height
        for k, im in enumerate(TXT):
            y += G[k]
            if k == 0:
                p = _ease((t - 1.0) / 0.8)
                if p > 0:
                    n = np.array(im).astype(np.float32); xs = np.arange(n.shape[1]) / n.shape[1]; n[:, :, 3] *= np.clip((p * 1.15 - xs) / 0.15, 0, 1)[None, :]
                    c.alpha_composite(Image.fromarray(n.astype(np.uint8), "RGBA"), ((W - im.width) // 2, y))
            else:
                p = _ease((t - 1.5 - 0.25 * (k - 1)) / 0.6)
                if p > 0: c.alpha_composite(_alpha(im, p), ((W - im.width) // 2, y + int(16 * (1 - p))))
            y += im.height
        p = _ease((t - 2.3) / 0.6)
        if p > 0 and usuario_img is not None: c.alpha_composite(_alpha(usuario_img, p), ((W - usuario_img.width) // 2, y + 70))
        return c.convert("RGB")
    return plate
