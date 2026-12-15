"""Atajos para escribir build(R) en conf.py sin repetir código. Uso:  K = kit.Kit(R)
K.two(...) titular de dos líneas, K.titular_capas(...) titular con letras detrás y delante de la persona, K.bgv(...) b-roll detrás de la persona, K.button(...) botón con clic,
K.whip(t) barrido de transición, K.glitter(t) overlay de brillo, K.card(...) tarjeta con entrada de resorte."""
import math, numpy as np
from PIL import Image
from fx import paste_c, text_img, font, W, H, BR, WHITE
from gfx import clamp
import ui, dop
def fitw(im, mw=960):
    return im if im.width <= mw else im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)
def two(cv, a, t, top, big, t0, tb, t1, y=300):
    """titular de dos líneas: la de arriba entra con barrido en t0, la grande se enfoca en tb y todo sale en t1"""
    i = clamp((t - t0) / 0.3); o = clamp((t - (t1 - 0.3)) / 0.3)
    if i <= 0 or o >= 1: return
    dy = -40 * ui.expo(o); al = a * (1 - o)
    paste_c(cv, ui.slide_reveal(top, i), W / 2, y + dy, alpha=al)
    q = clamp((t - tb) / 0.35)
    if q > 0:
        im, e = ui.blur_in(big, q)
        paste_c(cv, im, W / 2, y + (ui.ink_h(top) + ui.ink_h(big)) / 2 + 18 + dy, scale=1.06 - 0.06 * e, alpha=al * e)
SALIDA = 0.5   # los subtítulos siguen apagados mientras el titular o la tarjeta termina de salir
class Kit:
    def __init__(s, R): s.R = R; s._glit = []; s._cur = None
    def zoom_en(s, t):
        """zoom de la frase que suena en el segundo t (de SENTS)"""
        n = t * s.R.FPS
        return next((c["zoom"] for c in s.R.CLIPS if c["f0"] <= n < c["f0"] + c["nf"]), 1.0)
    def libre(s, y, alto=80):
        """devuelve una y que no pisa la franja de los subtítulos (YCAP): si choca, sube el texto por encima de ella"""
        yc = s.R.conf.YCAP; a0, a1 = yc - 70, yc + 95
        if y + alto / 2 < a0 or y - alto / 2 > a1: return y
        s.R.aviso(f"un texto en y={int(y)} chocaba con los subtítulos (y={yc}): lo subí a y={int(a0 - alto / 2 - 20)}"); return a0 - alto / 2 - 20
    fitw = staticmethod(fitw); two = staticmethod(two)
    def titular(s, arriba, grande, t0, tb, t1, y=300, size_a=66, size_g=140, nocap=True):
        """registra un titular de dos líneas (arriba en claro, grande en acento) entre t0 y t1"""
        A = ui.TS(arriba, size_a, "Black"); G = fitw(ui.TS(grande, size_g, "Black", ui.GOLD))
        if not nocap: y = s.libre(y + ui.ink_h(G) / 2, ui.ink_h(A) + ui.ink_h(G) + 40) - ui.ink_h(G) / 2
        s.R.add(lambda cv, tl, a: two(cv, a, t0 + tl, A, G, t0, tb, t1 + 5, y), t0, t1, layer=3)
        if nocap: s.R.NOCAP.append((t0 - 0.05, t1 + SALIDA))
    def titular_capas(s, detras, delante=None, t0=0.0, t1=1.0, y=None, size=250, size_f=72, y_f=None, t_delante=None, al_frente=None, cruza=0, color=None, nocap=True):
        """titular con profundidad: el texto grande pasa POR DETRÁS de la persona (necesita máscara) y la línea pequeña va POR DELANTE.
        detras: palabra o frase corta, grande, en el color de acento. y es su centro: por defecto queda sobre la coronilla
        (calculada con ZCY, CABEZA y el zoom), para que la cabeza tape solo la parte baja de las letras y se lea entero.
        delante: línea pequeña en claro, delante de la persona, a la altura del pecho (y_f=1240 por defecto). Entra en t_delante.
        al_frente: segundo en que el texto grande salta de detrás hacia delante de la persona (None: se queda detrás).
        cruza: 1 entra deslizándose desde la derecha por detrás, -1 desde la izquierda, 0 entra enfocándose en su sitio."""
        if y is None: y = (list(s.R.conf.ZCY.values()) or [740])[0] - getattr(s.R.conf, "CABEZA", 195) * s.zoom_en(t0) - 10   # centro del texto sobre la coronilla
        G = fitw(ui.TS(detras, size, "Black", color or ui.GOLD), 1040); tf = al_frente if al_frente is not None else t1
        def fb(cv, tl, a):
            if cruza:
                e = ui.expo(tl / 0.7); paste_c(cv, G, W / 2 + cruza * (1 - e) * W * 0.95, y, alpha=a * clamp(tl / 0.15))
            else:
                im, e = ui.blur_in(G, tl / 0.35); paste_c(cv, im, W / 2, y, scale=1.08 - 0.08 * e, alpha=a * e)
        s.R.behind(fb, t0, tf, dout=0.3 if al_frente is None else 0.0)
        if al_frente is not None:   # el mismo texto, ya delante de la persona, con un pequeño impulso
            def ff(cv, tl, a): paste_c(cv, G, W / 2, y, scale=1.0 + 0.05 * math.exp(-tl * 9) * math.cos(tl * 14), alpha=a)
            s.R.add(ff, tf, t1, layer=3)
        if delante:
            F = fitw(ui.TS(delante, size_f, "Black")); yf = y_f if y_f is not None else 1240
            if not nocap: yf = s.libre(yf, ui.ink_h(F) + 30)
            td = t_delante if t_delante is not None else t0 + 0.15
            s.R.add(lambda cv, tl, a: paste_c(cv, ui.slide_reveal(F, tl / 0.3), W / 2, yf, alpha=a), td, t1, layer=4)
        if nocap: s.R.NOCAP.append((t0 - 0.05, t1 + SALIDA))
    # estilos de línea para frase_capas: (fuente, tamaño, color, detrás de la persona)
    ESTILOS = {"xs": ("S-Medium", 40, None, False),     # mínima: una palabra suelta metida en la esquina de una grande
               "s": ("S-Medium", 58, None, False),      # pequeña, sans: palabras de enlace
               "b": ("S-Black", 150, None, False),      # grande y gruesa, sans: la idea
               "bd": ("S-Black", 170, None, True),      # grande y gruesa DETRÁS de la persona (es lo que se usa para una "b" puesta arriba)
               "k": ("SerifB", 270, "acento", True),     # palabra clave: cursiva de la marca, enorme, en acento, DETRÁS de la persona
               "kc": ("SerifB", 270, None, True),        # igual, en claro y algo transparente
               "kf": ("SerifB", 190, "acento", False)}   # palabra clave delante de la persona (para la zona del pecho)
    def frase_capas(s, t0, t1, arriba=(), abajo=(), y=None, y2=None, nocap=True, estilos=None, oscurecer=0.45, grande_detras=True, lado=0, entrada="auto", ancho=None, todo_detras=False):
        """La frase hablada convertida en titular con profundidad, como en los reels de tipografía mixta: líneas apiladas de tamaños y
        fuentes distintas, la palabra clave enorme en cursiva detrás de la persona y el resto delante. Sustituye a los subtítulos del tramo.
        arriba / abajo: listas de (texto, estilo, t_entrada). 'arriba' se apila hacia arriba desde un poco por debajo de la coronilla
        (y): las letras quedan SOBRE la cabeza y la persona solo les tapa la parte baja, así se leen enteras. 'abajo' se apila
        hacia abajo desde el pecho (y2). La altura de la coronilla se calcula con ZCY, CABEZA (195 px por defecto en conf.py: distancia
        del centro de la cara a la coronilla con zoom 1) y el zoom de la frase. grande_detras: una "b" puesta arriba también va detrás. Cada línea entra cuando se dice (t_entrada, con R.cue) y todas salen juntas en t1.
        estilo: "xs" mínima, "s" pequeña, "b" grande gruesa, "k" clave detrás en acento, "kc" clave detrás en claro, "kf" clave delante.
        Una línea puede llevar un cuarto valor entre -1 y 1 que la corre a la izquierda o a la derecha (para escalonar las líneas
        y meter las pequeñas en la esquina de una grande). lado: dónde se apoya el titular. 0 centrado; -1 alineado al borde izquierdo;
        1 alineado al borde derecho (las líneas quedan algo más pequeñas y el titular cambia de sitio en pantalla).
        ancho: ancho máximo de las líneas en px. todo_detras: todas las líneas pasan por detrás de la persona. entrada: por dónde entran las líneas, con estela de movimiento. "auto" (las grandes alternan
        izquierda y derecha y las pequeñas suben desde abajo), "lados", "izq", "der", "abajo" o "enfoque" (aparecen en su sitio).
        oscurecer: cuánto se apaga el fondo detrás de la persona mientras dura la frase (0 a 1), para que las letras se lean
        sobre fondos claros o cargados. La persona no se oscurece.
        Necesita máscara para las líneas de detrás. Usa de 2 a 4 líneas por frase y una sola palabra clave, de 6 letras o más:
        una palabra corta detrás de la cabeza no se lee."""
        E = dict(s.ESTILOS); E.update(estilos or {}); zc = (list(s.R.conf.ZCY.values()) or [740])[0]
        if y is None: y = zc - getattr(s.R.conf, "CABEZA", 195) * s.zoom_en(t0) + 55
        y2 = zc + 340 if y2 is None else y2
        N = lambda g: [(l[0], l[1], l[2], l[3] if len(l) > 3 else 0) for l in g]; arriba, abajo = N(arriba), N(abajo)
        if grande_detras: arriba = [(t, "bd" if st == "b" else st, te, dx) for t, st, te, dx in arriba]
        M = getattr(s.R.conf, "MARGEN_X", 90)   # margen lateral seguro: las redes recortan y tapan los bordes
        s._entrada = entrada; maxw = min(ancho or (W - 2 * M if lado == 0 else 760), W - 2 * M)
        if todo_detras: E = {k: (v[0], v[1], v[2], True) for k, v in E.items()}
        def tinta(im):   # columnas que ocupa de verdad la letra (sin la sombra): la cursiva se sale de su caja
            a = np.asarray(im); c = np.where(((a[..., 3] > 200) & (a[..., :3].max(-1) > 90)).any(0))[0]
            return (int(c[0]), int(c[-1]) + 1) if len(c) else (50, im.width - 50)
        def xde(im, dx):   # centro x de una línea según la alineación del titular; la letra nunca pasa del margen seguro
            l, r = im.info["tinta"]; iw = r - l; off = (l + r) / 2 - im.width / 2
            if lado < 0: c = min(M + max(0, dx) * 140, W - M - iw) + iw / 2
            elif lado > 0: c = max(W - M + min(0, dx) * 140, M + iw) - iw / 2
            else: c = min(max(W / 2 + dx * 260, M + iw / 2), W - M - iw / 2)
            return c - off
        if oscurecer > 0 and any(E[st][3] for _, st, _, _ in list(arriba) + list(abajo)):
            g = np.clip(1.25 - np.linspace(0, 1, H) / 0.62, 0, 1) ** 0.8 * oscurecer * 255   # negro arriba que se disuelve hacia la mesa
            D = Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [Image.fromarray(np.tile(g.astype(np.uint8)[:, None], (1, W)))])
            def dim(cv, tl, a, D=D):
                k = a * clamp(tl / 0.25); cv.alpha_composite(D if k >= 0.999 else Image.merge("RGBA", D.split()[:3] + (D.getchannel("A").point(lambda v: int(v * k)),)))
            s.R.behind(dim, t0, t1, dout=0.25)
        def img(txt, st):
            f, size, col, det = E[st]; c = ui.GOLD if col == "acento" else (col or WHITE)
            im = fitw(text_img(txt, font(f, size), c), maxw + 100); l, r = tinta(im)
            if r - l > maxw: k = maxw / (r - l); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); l, r = tinta(im)
            im.info["tinta"] = (l, r)
            if st == "kc": im.putalpha(im.getchannel("A").point(lambda v: int(v * 0.62)))
            return im, det
        def pon(grupo, borde, sentido):
            ims = [img(t, st) + (st, te, dx) for t, st, te, dx in grupo]; cur = borde
            if sentido < 0 and ims:   # la pila de arriba no pasa del margen superior seguro: si no cabe, se achica entera
                tot = sum(ui.ink_h(im) * (0.84 if det else 1) + (0 if det else 14) for im, det, *_ in ims); k = (borde - getattr(s.R.conf, "MARGEN_Y", 285)) / max(1, tot)
                if k < 1:
                    def ach(im):
                        q = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS); q.info["tinta"] = tinta(q); return q
                    ims = [(ach(x[0]),) + tuple(x[1:]) for x in ims]
            for k, (im, det, st, te, dx) in (list(enumerate(ims))[::-1] if sentido < 0 else list(enumerate(ims))):
                h = ui.ink_h(im); cy = cur + sentido * h / 2; s._linea(im, det, st, xde(im, dx), cy, te, t1, lado)
                cur = cy + sentido * h / 2 + sentido * (-0.16 * h if det else 14)   # la palabra clave se monta sobre la línea vecina
        pon(arriba, y, -1); pon(abajo, y2, +1)
        if nocap: s.R.NOCAP.append((t0 - 0.05, t1 + SALIDA))
    BLOQUE = {"s": ("S-Bold", 84, None), "b": ("S-Black", 200, None), "k": ("SerifB", 280, "acento"), "kc": ("SerifB", 280, None), "kf": ("SerifB", 280, "acento")}
    def frase_bloque(s, t0, t1, lineas, yc=None, corte=None, oscurecer=0.45, nocap=True, estilos=None, ancho=None):
        """Variante de frase_capas para palabras LARGAS. Con palabras cortas el texto se vuelve incomprensible: por defecto usa frase_capas.
        La frase como UN bloque compacto alrededor de la cara: líneas muy grandes, apiladas y montadas unas sobre otras.
        Las líneas que quedan a la altura de la cabeza pasan POR DETRÁS de la persona (la cabeza les tapa el centro y se leen por
        los lados) y las que quedan por debajo del mentón van POR DELANTE, cruzando el cuello y el pecho. El motor decide la capa
        de cada línea por su altura: no hay que indicarla.
        lineas: lista de (texto, estilo, t_entrada), de arriba hacia abajo. Estilos: "b" grande gruesa, "s" pequeña gruesa,
        "k" cursiva de la marca en acento, "kc" cursiva en claro translúcido. De 2 a 4 líneas, cortas (1 a 2 palabras).
        ancho: ancho en px que ocupa cada línea grande (960 de 1080).
        yc: centro vertical del bloque (por defecto un poco bajo el centro de la cara). corte: altura del mentón, donde se
        pasa de detrás a delante (por defecto ZCY + 150). Necesita máscara."""
        E = dict(s.BLOQUE); E.update(estilos or {}); zc = (list(s.R.conf.ZCY.values()) or [740])[0]
        yc = zc + 120 if yc is None else yc; corte = zc + 175 if corte is None else corte
        ancho = min(ancho or 900, W - 2 * getattr(s.R.conf, "MARGEN_X", 90))
        ims = []
        for txt, st, te in lineas:
            f, size, col = E[st]; c = ui.GOLD if col == "acento" else (col or WHITE)
            if st != "s":   # cada línea grande se ajusta para ocupar casi todo el ancho, como en la referencia: las cortas salen enormes
                w0 = text_img(txt, font(f, size), c, shadow=False).width - 100
                size = int(size * min(1.9, max(0.5, ancho / max(1, w0))))
            im = fitw(text_img(txt, font(f, size), c), ancho + 100); im.info["txt"] = txt
            if st == "kc": im.putalpha(im.getchannel("A").point(lambda v: int(v * 0.7)))
            ims.append((im, ui.ink_h(im), st, te))
        paso = [h * (0.70 if st.startswith("k") else 0.90) for _, h, st, _ in ims]   # las líneas se montan: la cursiva más
        alto = sum(paso[:-1]) + ims[-1][1]; cur = yc - alto / 2; hay_detras = False; pos = []
        for (im, h, st, te), p in zip(ims, paso):
            cy = cur + h / 2; det = cy < corte; hay_detras |= det; pos.append((im, det, st, cy, te)); cur += p
            if det and st != "s" and cy > zc - 120 and len(im.info.get("txt", "")) < 9:
                s.R.aviso(f'frase_bloque: "{im.info["txt"]}" es corta y queda a la altura de la cara: la cabeza le tapa el centro. Usa frase_capas o ponla en la última línea')
        if oscurecer > 0 and hay_detras: s._apagar(t0, t1, oscurecer)
        s._entrada = "auto"
        for im, det, st, cy, te in pos: s._linea(im, det, "b" if st != "s" else "s", W / 2, cy, te, t1)
        if nocap: s.R.NOCAP.append((t0 - 0.05, t1 + SALIDA))
    def _apagar(s, t0, t1, k0):
        g = np.clip(1.25 - np.linspace(0, 1, H) / 0.62, 0, 1) ** 0.8 * k0 * 255
        D = Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [Image.fromarray(np.tile(g.astype(np.uint8)[:, None], (1, W)))])
        def dim(cv, tl, a):
            k = a * clamp(tl / 0.25); cv.alpha_composite(D if k >= 0.999 else Image.merge("RGBA", D.split()[:3] + (D.getchannel("A").point(lambda v: int(v * k)),)))
        s.R.behind(dim, t0, t1, dout=0.25)
    def _linea(s, im, det, st, cx, cy, te, t1, lado=0):
        ent = getattr(s, "_entrada", "auto"); chica = st in ("s", "xs")
        if ent == "auto":      # las pequeñas suben desde abajo; las grandes entran por el lado donde se apoya el titular, o alternando si va centrado
            if chica: ent = "abajo"
            elif lado: ent = "izq" if lado < 0 else "der"
            else: s._alt = getattr(s, "_alt", 0) + 1; ent = "izq" if s._alt % 2 else "der"
        elif ent == "lados": s._alt = getattr(s, "_alt", 0) + 1; ent = "izq" if s._alt % 2 else "der"
        dist = 0.45 if chica else 1.0
        def mov(tl):   # entra desde un lado o desde abajo con estela de movimiento y se asienta en 0.3 s
            e = ui.expo(tl / 0.3)
            if e >= 0.985: return im, 1.0, 0, 0
            k = 1 + 14 * (1 - e)
            if ent in ("izq", "der"):
                q = im.resize((max(2, int(im.width / k)), im.height), Image.BOX).resize((int(im.width * (1 + 0.4 * (1 - e))), im.height), Image.BILINEAR)
                return q, min(1, 0.3 + e), (-1 if ent == "izq" else 1) * 340 * dist * (1 - e), 0
            q = im.resize((im.width, max(2, int(im.height / k))), Image.BOX).resize((im.width, int(im.height * (1 + 0.5 * (1 - e)))), Image.BILINEAR)
            return q, min(1, 0.3 + e), 0, 180 * dist * (1 - e)
        if ent == "enfoque":
            def fn(cv, tl, a):
                q, e = ui.blur_in(im, tl / 0.3); paste_c(cv, q, cx, cy, scale=1.10 - 0.10 * e, alpha=a * e)
        else:
            def fn(cv, tl, a):
                q, al, dx, dy = mov(tl); paste_c(cv, q, cx + dx, cy + dy, alpha=a * al)
        if det: s.R.behind(fn, te, t1, dout=0.2)
        else: s.R.add(fn, te, t1, dout=0.2, layer=3)
    def card(s, fn, t0, t1, y=1420, nocap=True, layer=3):
        """tarjeta con entrada de resorte. fn(tl) devuelve la imagen de la tarjeta (por ejemplo lambda tl: ui.req_card(tl, rows))"""
        s.R.add(lambda cv, tl, a: ui.place(cv, fn(tl), W / 2, y, tl, a=a), t0, t1, layer=layer)
        if nocap: s.R.NOCAP.append((t0 - 0.05, t1 + SALIDA))
    def bgv(s, path, src0, t0, t1, h=1060, focus=0.5, fin=0.6):
        """b-roll en video detrás de la persona (necesita máscara): entra y sale con fundido suave"""
        get = dop.back_video(path, src0, t1 - t0 + 1.0, h, focus)
        def fn(cv, tl, a):
            p = tl / fin if fin > 0 else 1.0; p = p * p * (3 - 2 * p) if p < 1 else 1.0
            sc = 1.04 - 0.02 * min(1, tl / 1.2) - 0.008 * tl
            paste_c(cv, get(tl), W / 2, h / 2 - 30, scale=sc, alpha=a * p)
        s.R.behind(fn, t0 - (0.2 if fin > 0 else 0), t1, dout=0.55)
    def whip(s, t, d=0.45):
        """barrido con desenfoque de movimiento centrado en t, con su sonido de transición"""
        def fn(img, tt, t=t, d=d):
            k = (tt - (t - d / 2)) / d
            return ui.whip(img, k, strength=35) if 0 <= k <= 1 else img
        s.R.POST.append(fn); s.R.fx(t - 0.3, "trans")
    def glitter(s, t, d=1.1, g=0.35):
        """overlay de brillo en modo screen (usa dop.GLITTER de la biblioteca)"""
        if not s._glit: s._glit.append(dop.frames(dop.GLITTER, 1.0, 1.4, 540, 960))
        s.R.OVL.append((t, d, s._glit[0], g, dop.ymask(bottom=(1000, 1250))))
    def button(s, t0, tclick, t1, label=None, y=1500):
        """botón que late, con un cursor que llega y hace clic en tclick"""
        label = label or BR["boton"]; s._cur = s._cur or ui.cursor(); cur = s._cur
        def fn(cv, tl, a):
            tc_ = tclick - t0; pr = 1.0 if tl >= tc_ else 0.0
            g = 0.5 + 0.5 * math.sin(tl * 4.5) ** 2 if tl < tc_ else 1.0
            sc_ = 1 - 0.05 * math.sin(clamp((tl - tc_) / 0.16) * math.pi) if tl >= tc_ else 1
            ui.place(cv, ui.glow_button(label, g, pr), W / 2, y, tl, a=a * sc_)
            m = (tl - (tc_ - 0.55)) / 0.5
            if m > 0:
                cx = 980 - 250 * ui.expo(min(1, m)); cy = y + 260 - 200 * ui.expo(min(1, m))
                paste_c(cv, cur, cx + 30, cy + 37, alpha=a * clamp(m * 3))
        s.R.add(fn, t0, t1, dout=0.2, layer=4); s.R.NOCAP.append((t0 - 0.05, t1 + 0.3)); s.R.fx(tclick, "tap")


LADOS = [0, -1, 1, 0, 1, -1]                 # rotación horizontal cuando la fila no indica lado
ZONAS = ["partido", "lado_der", "pecho", "arriba", "lado_izq", "partido", "pecho", "lado_der", "arriba", "lado_izq"]   # rotación de zonas para filas con "lineas"
SONIDOS = ["whoosh", "glint", "air", "ding", "sub"]   # paleta que rota: nunca el mismo sonido dos veces seguidas

def titulares(R, tabla, sonido="algunos", ubicacion="variada"):
    """Arma todos los titulares del video a partir de una tabla, sin escribir tiempos a mano.
    Cada fila es un dict con la frase y sus líneas. Hay dos formas de dar las líneas:
        lineas:  [(texto, estilo, palabra_hablada[, corrimiento])] de arriba hacia abajo. El motor elige la ZONA de la pantalla y la
                 cambia en cada titular (o la fijas con zona=...):
                   "partido"   las primeras líneas sobre la cabeza (detrás) y la última en el pecho (delante)
                   "arriba"    todo sobre la cabeza, detrás de la persona
                   "pecho"     todo en el pecho, delante de la persona
                   "lado_izq"  bloque estrecho a la altura de la cara, pegado al borde izquierdo, detrás de la persona
                   "lado_der"  lo mismo al borde derecho
        arriba / abajo:  para decidir a mano qué va sobre la cabeza (detrás) y qué en el pecho (delante)
    Otras claves de la fila:
        frase:   índice de la frase en SENTS
        hasta:   palabra hablada donde termina el titular (opcional; sin ella dura hasta el siguiente titular de la frase o hasta el final de la frase)
        lado:    -1 izquierda, 0 centro, 1 derecha. Sin indicarlo rota sola
        sonido:  nombre de un sonido para forzarlo en este titular ("whoosh", "air", "glint", "ding", "sub", "pop", "tick") o False para dejarlo mudo
        y cualquier opción de frase_capas: oscurecer, entrada, y, y2, ancho
    palabra_hablada es la palabra que hace entrar la línea (se busca en orden dentro de la frase; None = al empezar la frase).
    Estilos: "xs" mínima, "s" pequeña, "b" grande gruesa, "k" cursiva en acento, "kc" cursiva en claro translúcido, "kf" cursiva delante.
    sonido="algunos" (por defecto): suena más o menos la mitad de los titulares, empezando por el primero, con un sonido distinto cada vez
    y uno solo por titular, puesto en su palabra más grande. sonido="todos" o sonido=False cambian esa regla."""
    K = Kit(R); filas = []; zc = (list(R.conf.ZCY.values()) or [740])[0]
    ptr = {}; nz = 0; previa = None
    delante = lambda l: (l[0], "kf" if l[1] in ("k", "kc") else l[1]) + tuple(l[2:])   # en el pecho la cursiva va delante: detrás la tapa el cuerpo
    for f in tabla:
        f = dict(f); i = f["frase"]; s, e = R.sent_range(i); p = ptr.get(i, s - 0.01)
        if "lineas" in f:      # el motor reparte las líneas según la zona
            L = list(f.pop("lineas")); z = f.pop("zona", None)
            if z is None:
                z = ZONAS[nz % len(ZONAS)] if ubicacion == "variada" else "partido"; nz += 1
                if ubicacion == "variada" and z == previa: z = ZONAS[nz % len(ZONAS)]; nz += 1   # nunca dos seguidos en el mismo sitio
            if z == "partido" and len(L) < 2: z = "arriba" if previa != "arriba" else "pecho"
            previa = z
            if z == "partido": f["arriba"], f["abajo"] = L[:-1], [delante(L[-1])]
            elif z == "pecho":
                f["arriba"], f["abajo"] = [], [delante(l) for l in L]; f.setdefault("oscurecer", 0); f.setdefault("y2", zc + 270)
            elif z == "arriba": f["arriba"], f["abajo"] = L, []
            else:      # bloque junto a la cara: solo cabe si la persona deja sitio a los lados (está lejos de la cámara)
                f["arriba"], f["abajo"] = L, []; f["lado"] = -1 if z == "lado_izq" else 1
                hueco = W / 2 - getattr(R.conf, "MEDIA_CABEZA", 170) * K.zoom_en(s) - getattr(R.conf, "MARGEN_X", 90) - 20
                if hueco >= 300 or "ancho" in f:
                    f.setdefault("ancho", int(min(hueco, 460))); f.setdefault("todo_detras", True); f.setdefault("y", zc + 150)
                # si no cabe, el titular va sobre la cabeza pegado a ese lado: sigue cambiando de sitio y no lo tapa la cara
        G = {"arriba": [], "abajo": []}
        for g in ("arriba", "abajo"):
            for l in f.get(g, ()):
                txt, st, w = l[0], l[1], l[2]; dx = l[3] if len(l) > 3 else 0
                if w is not None: p = R.cue(w, p + 0.01)
                G[g].append((txt, st, max(s, p - 0.04), dx))
        fin = R.cue(f["hasta"], p + 0.01) - 0.15 if f.get("hasta") else None
        if f.get("hasta"): p = fin
        ptr[i] = p
        filas.append((i, e, G, fin, {k: v for k, v in f.items() if k not in ("frase", "arriba", "abajo", "hasta", "sonido")}, f.get("sonido")))
    PESO = {"k": 4, "kc": 4, "kf": 4, "b": 3, "bd": 3, "s": 1, "xs": 0}
    nl = 0; ns = 0; desde = 9
    for n, (i, e, G, fin, op, son) in enumerate(filas):
        lineas = G["arriba"] + G["abajo"]; t0 = lineas[0][2]
        if fin is None:
            sig = filas[n + 1] if n + 1 < len(filas) and filas[n + 1][0] == i else None
            fin = (sig[2]["arriba"] + sig[2]["abajo"])[0][2] - 0.03 if sig else e - 0.3
        if "lado" not in op and ubicacion == "variada": op["lado"] = LADOS[nl % len(LADOS)]; nl += 1
        K.frase_capas(t0, fin, arriba=G["arriba"], abajo=G["abajo"], **op)
        # sonido: uno por titular como mucho, en su línea de más peso
        tk = max(lineas, key=lambda l: PESO.get(l[1], 1))[2]; desde += 1
        if isinstance(son, str): R.fx(tk, son); desde = 0
        elif son is False or not sonido: pass
        elif sonido == "todos" or n == 0 or desde >= 1 + (ns % 2):
            R.fx(tk, SONIDOS[ns % len(SONIDOS)]); ns += 1; desde = 0
    if not getattr(R.conf, "CAPS", None):   # sin letras simples todo el texto va en titulares: cada frase necesita al menos uno
        sin = [i for i in range(len(R.conf.SENTS)) if i not in {fl[0] for fl in filas}]
        if sin: R.aviso(f"CAPS=None y las frases {sin} no tienen titular: quedarían sin texto. Añádeles uno en TITULARES")
    return K
