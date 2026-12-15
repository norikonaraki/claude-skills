"""Motor de titulares dinámicos: monta las frases, recorta pausas, compone cada fotograma con PIL y lo manda a ffmpeg.
Se ejecuta dentro de la carpeta de proyecto, proyectos/<nombre>/ en el skill (donde está conf.py):
     python3 <skill>/motor/render.py plan                 clips, tiempos de salida de cada frase y de cada palabra
     python3 <skill>/motor/render.py test 3.2 10.5 ...    fotogramas de prueba en test/ (segundos de SALIDA)
     python3 <skill>/motor/render.py salida.mp4           render completo
     CONF=conf_b python3 <skill>/motor/render.py ...      usar otra configuración
"""
import sys, os, json, subprocess, math, shutil, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(D); P = os.getcwd()
sys.path[:0] = [P, D, os.path.join(KIT, "comun")]
from fx import *
import importlib, cierre as _cierre, caps as _caps
conf = importlib.import_module(os.environ.get("CONF", "conf"))
for _k, _v in dict(SIL_ABOVE=9, PAUSA=99, MARGEN=(0.08, 0.12), ROOMTONE=(0.0, 0.5), ROOMTONE_G=0.0, SFX_G=1.0, ZCY={}, YCAP=1130,
                   FIX={}, REPL={}, HL=[], WSHIFT=0.0, VOZ_PURA=True, XFADE=0.0, CAPS="mini", CIERRE=None).items():
    if not hasattr(conf, _k): setattr(conf, _k, _v)
if not hasattr(conf, "YCAP_BW"): conf.YCAP_BW = conf.YCAP
if not hasattr(conf, "TAIL"): conf.TAIL = _cierre.TAIL.get(conf.CIERRE, 0) if (conf.CIERRE or hasattr(conf, "endcard")) else 0

SR = 48000
TAKES = conf.TAKES
TAKE0 = next(iter(TAKES))

# ---------------- pausas por energia ----------------
_en = {}
def energy(take):
    if take not in _en:
        a, sr = sf.read(TAKES[take]["asr"]); a = a if a.ndim == 1 else a.mean(1)
        n = int(0.02 * sr); m = len(a) // n; e = 20 * np.log10(np.sqrt((a[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)
        _en[take] = (e, np.percentile(e, 95))
    return _en[take]
def speech_runs(take, s0, s1, minpause, pre, post):
    e, p95 = energy(take); thr = np.percentile(e, 8) + conf.SIL_ABOVE
    i0, i1 = int(s0 / 0.02), int(s1 / 0.02); sil = e[i0:i1] < thr
    runs = []; cur = s0; k = 0; n = len(sil)
    while k < n:
        if sil[k]:
            j = k
            while j < n and sil[j]: j += 1
            a, b = s0 + k * 0.02, s0 + j * 0.02
            if b - a >= minpause and k > 0 and j < n:
                runs.append((cur, a + post)); cur = b - pre
            k = j
        else: k += 1
    runs.append((cur, s1)); return [(a, b) for a, b in runs if b - a > 0.05]

# ---------------- montaje ----------------
def build_clips():
    clips = []  # dict(take, s0, s1, sent, zoom)
    for si, (take, s0, s1, zm) in enumerate(conf.SENTS):
        for a, b in speech_runs(take, s0, s1, conf.PAUSA, *conf.MARGEN):
            clips.append(dict(take=take, s0=a, s1=b, sent=si, zoom=zm))
    # frames por clip (redondeo acumulado) => audio exacto
    t = 0.0; f = 0
    for c in clips:
        t += (c["s1"] - c["s0"]); nf = int(round(t * FPS)) - f
        c["f0"] = f; c["nf"] = nf; f += nf
    return clips, f
CLIPS, NSPEECH = build_clips()
NTAIL = int(conf.TAIL * FPS)
NTOT = NSPEECH + NTAIL

def M(take, t):
    """tiempo de origen de una toma -> segundo de salida"""
    best = None
    for c in CLIPS:
        if c["take"] != take: continue
        if c["s0"] - 0.001 <= t <= c["s1"] + 0.001: return (c["f0"] + (t - c["s0"]) * FPS) / FPS
        if t < c["s0"] and (best is None or c["s0"] < best[0]): best = (c["s0"], c["f0"] / FPS)
    return best[1] if best else NSPEECH / FPS
def sent_range(si):
    cs = [c for c in CLIPS if c["sent"] == si]; return cs[0]["f0"] / FPS, (cs[-1]["f0"] + cs[-1]["nf"]) / FPS
def sent_starts(): return sorted(set(sent_range(i)[0] for i in range(len(conf.SENTS))))

# ---------------- palabras ----------------
def load_words():
    out = []
    for si, (take, s0, s1, zm) in enumerate(conf.SENTS):
        sh = getattr(conf, "WSHIFT", 0.0)   # la transcripcion va adelantada respecto a la voz real
        ws = [(w[0] + sh, w[1] + sh, w[2]) for s in json.load(open(TAKES[take]["words"])) for w in s["w"]]
        ws = [w for w in ws if w[1] > s0 + 0.05 and (w[0] + w[1]) / 2 < s1]
        fix = conf.FIX.get(si)
        if fix is not None:
            toks = fix.split()
            if len(toks) != len(ws):  # reparte los tiempos por posicion si cambia la cuenta
                st = [ws[min(len(ws) - 1, int(k * len(ws) / len(toks)))][0] for k in range(len(toks))]
                ws = [(st[k], 0, toks[k]) for k in range(len(toks))]
            else: ws = [(w[0], w[1], toks[k]) for k, w in enumerate(ws)]
        for w in ws:
            tx = w[2].strip(); tx = getattr(conf, "REPL", {}).get(tx, tx)
            if out and out[-1]["sent"] != si and out[-1]["w"].lower().strip(".,") == tx.lower().strip(".,"): continue
            out.append(dict(t=M(take, max(w[0], s0)), w=tx, sent=si))
    return out
WORDS = load_words()
def cue(word, after=0.0):
    for w in WORDS:
        if w["t"] >= after - 1e-6 and w["w"].lower().strip(".,¿?¡!").startswith(word.lower()): return w["t"]
    raise KeyError(f"cue {word} after {after}")

# ---------------- elementos ----------------
PIP = []; ENDCARD = None; LASTF = [None]; PREV = dict(clip=None, img=None, last=None)
POST = []; OVL = []; ELS = []; NOCAP = []; SFX = []; COVER = []; BLUR = []; BW = []; LEAK = []; FLASH = []; PUNCH = []
class Dyn:
    def __init__(s, fn, t0, t1, dout=0.45, layer=1): s.fn, s.t0, s.t1, s.dout, s.layer = fn, t0, t1, dout, layer
    def draw(s, canvas, t):
        if t < s.t0 or t > s.t1 + s.dout: return
        if t <= s.t1: s.fn(canvas, t - s.t0, 1.0); return
        # salida suave: se desvanece, baja un poco y se encoge levemente (nunca de golpe)
        p = (t - s.t1) / s.dout; e = p * p * (3 - 2 * p)
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); s.fn(lay, t - s.t0, 1.0)
        if e > 0.01:
            sc = 1 - 0.04 * e; w2, h2 = int(W * sc), int(H * sc)
            lay2 = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); lay2.alpha_composite(lay.resize((w2, h2), Image.BILINEAR), ((W - w2) // 2, (H - h2) // 2 + int(24 * e))); lay = lay2
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (1 - e))))
        canvas.alpha_composite(lay)
def add(fn, t0, t1, dout=0.45, layer=1): ELS.append(Dyn(fn, t0, t1, dout, layer))
BEH = []; MASKS = []
def behind(fn, t0, t1, dout=0.2):
    """dibujo detrás de la persona (necesita máscara: tools/bin/seg en macOS o rembg en otros sistemas)"""
    BEH.append(Dyn(fn, t0, t1, dout)); MASKS.append((t0 - 0.05, t1 + dout + 0.05))
MDIR = os.path.join(P, "masks")
SEG = os.path.join(KIT, "tools", "bin", "seg")
_warn = set()
def aviso(msg):
    if msg not in _warn: _warn.add(msg); print("aviso:", msg, file=sys.stderr, flush=True)
def clip_of(n):
    for c in CLIPS:
        if c["f0"] <= n < c["f0"] + c["nf"]: return c
    return None
def mkey(c, n): return f"{c['take']}_{int(round((c['s0'] + (n - c['f0']) / FPS) * 1000))}.png"
def need_mask(n): return any(a <= n / FPS < b for a, b in MASKS)
def make_masks(frames):
    todo = [(n, clip_of(n)) for n in frames if clip_of(n) and not os.path.exists(os.path.join(MDIR, mkey(clip_of(n), n)))]
    if not todo: return
    os.makedirs(MDIR, exist_ok=True)
    if os.path.isfile(SEG):   # macOS: segmentación de personas de Apple Vision
        tin = os.path.join(P, "masks_in"); shutil.rmtree(tin, ignore_errors=True); os.makedirs(tin)
        for n, c in todo:
            img, _ = frame_at(n); img.save(os.path.join(tin, mkey(c, n)))
        try: rc = subprocess.run([SEG, tin, MDIR]).returncode
        except OSError: rc = 1   # binario de otro sistema o sin permiso de ejecución
        shutil.rmtree(tin, ignore_errors=True)
        if rc == 0: return
        aviso("tools/bin/seg falló; vuelve a correr instalar.sh para recompilarlo. Pruebo con rembg")
    try: from rembg import remove, new_session
    except ImportError:
        aviso("sin máscara de persona (falta tools/bin/seg o rembg): el b-roll detrás de la persona no se dibuja. Corre instalar.sh"); return
    ses = new_session("u2net_human_seg")
    for n, c in todo:
        img, _ = frame_at(n); remove(img, session=ses, only_mask=True).convert("L").save(os.path.join(MDIR, mkey(c, n)))
def load_mask(n):
    c = clip_of(n)
    if c is None: return None
    p = os.path.join(MDIR, mkey(c, n))
    return Image.open(p).convert("L").filter(ImageFilter.GaussianBlur(1.2)) if os.path.exists(p) else None
def fx(t, name): SFX.append((t, name))

# ---------------- subtitulos palabra a palabra ----------------
HL = set(conf.HL)
def chunks():
    out = []; cur = []
    for w in WORDS:
        cur.append(w); txt = " ".join(x["w"] for x in cur)
        if w["w"][-1:] in ".,?!" or len(cur) >= 3 or len(txt) >= 15:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CHUNKS = chunks()
def cap_hidden(t):
    return any(a <= t < b for a, b in NOCAP)
def draw_caps(canvas, t, ycap):
    if hasattr(conf, "draw_caps"): return conf.draw_caps(canvas, t, ycap, sys.modules[__name__])
    if conf.CAPS == "caja": return _caps.draw_caja(canvas, t, ycap, sys.modules[__name__])
    if conf.CAPS == "mini": return _caps.draw_mini(canvas, t, ycap, sys.modules[__name__])
    if not conf.CAPS: return
    for k, ch in enumerate(CHUNKS):
        t0 = ch[0]["t"]; t1 = CHUNKS[k + 1][0]["t"] if k + 1 < len(CHUNKS) else ch[-1]["t"] + 0.6
        t1 = min(t1, ch[-1]["t"] + 1.0, sent_range(ch[-1]["sent"])[1])
        if not (t0 <= t < t1) or cap_hidden(t0) or cap_hidden(t): continue
        imgs = []
        for w in ch:
            clean = w["w"].strip(".,")
            if not clean: continue
            hl = clean.lower().strip("¿?¡!") in HL
            key = (clean, hl)
            if key not in _capc:
                _capc[key] = text_img(clean, font("Serif", 76) if hl else font("S-Bold", 62), NEON if hl else WHITE)
            imgs.append((w, _capc[key]))
        if not imgs: return
        gap = 16; tw = sum(i.width - 100 for _, i in imgs) + gap * (len(imgs) - 1)
        x = W / 2 - tw / 2; ybase = ycap + 22  # todas las palabras sobre la misma linea base
        for w, im in imgs:
            p = ease((t - w["t"]) / 0.14)
            if t >= w["t"]:
                cy = ybase - im.info["base"] + im.height / 2 + 10 * (1 - p)
                paste_c(canvas, im, x + (im.width - 100) / 2, cy, alpha=p)
            x += im.width - 100 + gap
        return
_capc = {}

# ---------------- camara ----------------
def zoom_frame(img, z, cx=540, cy=900):
    if abs(z - 1) < 1e-3: return img
    w, h = W / z, H / z; x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# ---------------- lectura de clips ----------------
def take_filter(take):
    z = TAKES[take].get("zoom", 1.0); cx, cy = TAKES[take].get("c", (540, 960))
    if z == 1.0: return "null"
    w, h = int(round(W / z / 2) * 2), int(round(H / z / 2) * 2); x0 = int(min(max(cx - w / 2, 0), W - w)); y0 = int(min(max(cy - h / 2, 0), H - h))
    return f"crop={w}:{h}:{x0}:{y0},scale={W}:{H}:flags=lanczos"
def frames_of(c):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{c['s0']:.3f}", "-i", TAKES[c["take"]]["base"], "-frames:v", str(c["nf"]), "-vf", take_filter(c["take"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); last = None
    for k in range(c["nf"]):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            if last is None: last = Image.new("RGB", (W, H));
            yield last.copy(); continue
        last = Image.frombuffer("RGB", (W, H), b, "raw", "RGB", 0, 1); yield last
    p.stdout.close(); p.wait()
def frame_at(n):
    """un fotograma suelto (modo prueba)"""
    for c in CLIPS:
        if c["f0"] <= n < c["f0"] + c["nf"]:
            t = c["s0"] + (n - c["f0"]) / FPS
            cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", TAKES[c["take"]]["base"], "-frames:v", "1", "-vf", take_filter(c["take"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            b = subprocess.run(cmd, capture_output=True).stdout
            return Image.frombuffer("RGB", (W, H), b, "raw", "RGB", 0, 1).copy(), c
    return None, None

# ---------------- composicion ----------------
def draw_pip(cv, img, tl, y, d, clip):
    cy = conf.ZCY.get(clip["take"], 800) if clip else 800
    s = int(d * 1.9); x0 = 540 - s // 2; y0 = max(0, cy - int(s * 0.45))
    face = img.crop((x0, y0, x0 + s, y0 + s)).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, d * 4 - 1, d * 4 - 1], fill=255); face.putalpha(m.resize((d, d), Image.LANCZOS))
    ring = Image.new("RGBA", (d + 40, d + 40), (0, 0, 0, 0)); dr = ImageDraw.Draw(ring)
    sh = Image.new("RGBA", ring.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([14, 24, d + 26, d + 36], fill=(0, 0, 0, 110)); ring.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dr.ellipse([12, 12, d + 27, d + 27], fill=(255, 255, 255, 255)); ring.alpha_composite(face, (20, 20))
    paste_c(cv, ring, W / 2, y, scale=0.6 + 0.4 * back(tl / 0.3))

def endcard(tl, last):
    if hasattr(conf, "endcard"): return conf.endcard(tl, last)
    return _cierre.por_nombre(conf.CIERRE)(tl, last)

def compose(base, n, clip):
    t = n / FPS
    if ENDCARD is not None and t >= ENDCARD: return endcard(t - ENDCARD, LASTF[0])
    if base is None: base = Image.new("RGB", (W, H))
    z = clip["zoom"] if clip else 1.0
    for a, b, zz in PUNCH:
        if a <= t < b: z = zz
    img = zoom_frame(base, z, 540, conf.ZCY.get(clip["take"], 900) if clip else 900)
    # disolvencia corta en cada corte entre frases (el salto no se nota): mezcla con el ultimo cuadro de la toma anterior
    XF = getattr(conf, "XFADE", 0)
    if XF and clip is not None:
        if PREV["clip"] is not None and PREV["clip"] is not clip and n == clip["f0"]: PREV["last"] = PREV["img"]
        bwn = any(a <= t < b for a, b in BW)
        if n == clip["f0"]: PREV["same"] = PREV.get("z") is not None and abs(PREV["z"] - z) < 1e-3 and PREV.get("bw") == bwn
        k = (n - clip["f0"]) / (XF * FPS)
        # solo se disuelve entre planos con el mismo encuadre; si cambia el zoom o entra/sale el B/N, corte seco (sin doble imagen)
        if clip["f0"] > 0 and k < 1 and PREV["last"] is not None and PREV.get("same"): img = Image.blend(PREV["last"], img, (k * k * (3 - 2 * k)) * 0.85 + 0.15)
        PREV["clip"] = clip; PREV["img"] = img; PREV["z"] = z; PREV["bw"] = bwn
    for a, b in BLUR:
        if a <= t < b:
            p = min(1, (t - a) / 0.12, (b - t) / 0.12); img = img.filter(ImageFilter.GaussianBlur(22 * max(0, p)))
    bwon = False
    for a, b in BW:
        if a <= t < b: img = gray(img); bwon = True
    cv = img.convert("RGBA")
    act = [e for e in BEH if e.t0 <= t <= e.t1 + e.dout]
    if act:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for e in act: e.draw(lay, t)
        m = load_mask(n)
        if m is not None:   # sin máscara no se dibuja: taparía a la persona
            m = zoom_frame(m.convert("RGB"), z, 540, conf.ZCY.get(clip["take"], 900) if clip else 900).convert("L")
            inv = np.asarray(m); lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), 255 - inv)))
            cv.alpha_composite(lay)
    for kind, a, b in COVER:
        if a <= t < b:
            cv = bg(kind).copy()
            for p0, p1, py, pd in PIP:
                if p0 <= t < p1: draw_pip(cv, img, t - p0, py, pd, clip)
    for e in sorted(ELS, key=lambda e: e.layer):
        if e.layer < 5: e.draw(cv, t)
    if not any(a <= t < b for _, a, b in COVER) or True:
        draw_caps(cv, t, conf.YCAP_BW if bwon else conf.YCAP)
    for e in ELS:
        if e.layer >= 5: e.draw(cv, t)
    out = cv.convert("RGB")
    for a, d in LEAK:
        if a <= t < a + d: out = light_leak(out, (t - a) / d)
    for a, d, fr, g, ym in OVL:   # overlays reales (luz, brillo dorado)
        if a <= t < a + d:
            import dop; out = dop.overlay(out, fr, t - a, d, g, ym)
    for fn in POST: out = fn(out, t)
    for a, d in FLASH:
        if a <= t < a + d: out = flash(out, 1 - (t - a) / d)
    LASTF[0] = out
    return out

# ---------------- audio ----------------
PRIO = {"transA": 3, "transB": 3, "coins": 1, "ok": 1, "clickr": 0, "hit": 2, "shutter": 5, "paper": 4, "ui": 3, "trans": 3, "tap": 0, "roll": 1, "sub": 2, "boom": 2, "swish": 3, "glint": 4, "air": 5, "tick": 6, "thud": 2, "whoosh": 3, "swoosh": 3, "pop": 6, "riser": 3}
def thin(ev, win=0.32, keep=2):
    """nunca mas de 2 efectos casi juntos: en cada grupo cercano se quedan los de mayor prioridad"""
    if not getattr(conf, "SFX_AIRE", True): ev = [e for e in ev if e[1] not in ("swish", "air", "swoosh", "whoosh")]   # con SFX_AIRE=False los soplos van solo en transiciones
    ev = sorted(ev)
    out = []; grp = []
    def flush():
        g = sorted(grp, key=lambda e: PRIO.get(e[1], 9))[:keep]; seen = set(); res = []
        for e in g:
            if e[1] not in seen: seen.add(e[1]); res.append(e)
        out.extend(res)
    for e in ev:
        if grp and e[0] - grp[0][0] > win: flush(); grp = []
        grp.append(e)
    if grp: flush()
    return sorted(out)
def build_audio():
    vo = {k: sf.read(v["voice"])[0] for k, v in TAKES.items()}
    # nivel de voz por frase igualado (las dos tomas suenan parejas), tope +-3 dB
    def lvl(x):
        m = x.mean(1); n = int(0.05 * SR); k = len(m) // n; e = np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9; e = e[e > np.percentile(e, 50)]
        return 20 * np.log10(np.sqrt((e ** 2).mean()))
    segs = []
    for c in CLIPS:
        i0 = int((c["s0"] + 0.025) * SR); n = c["nf"] * SR // FPS; seg = vo[c["take"]][i0:i0 + n].copy()
        if len(seg) < n: seg = np.r_[seg, np.zeros((n - len(seg), 2))]
        segs.append(seg)
    L = [lvl(s) for s in segs]; ref = np.median(L)
    rt, _ = sf.read(TAKES[TAKE0]["voice"]); rt = rt[int(conf.ROOMTONE[0] * SR):int(conf.ROOMTONE[1] * SR)]
    fade = int(0.012 * SR); parts = []
    for c, seg, l in zip(CLIPS, segs, L):
        g = 1.0 if getattr(conf, 'VOZ_PURA', False) else 10 ** (np.clip(ref - l, -6, 6) / 20); seg = seg * g
        if conf.ROOMTONE_G > 0 and c["take"] != TAKE0:  # ambiente de la sala A debajo de la toma B: mismo "aire" entre tomas
            reps = int(np.ceil(len(seg) / len(rt))) + 1; bed = np.concatenate([rt] * reps)[:len(seg)]; seg = seg + bed * conf.ROOMTONE_G
        seg[:fade] *= np.linspace(0, 1, fade)[:, None]; seg[-fade:] *= np.linspace(1, 0, fade)[:, None]
        parts.append(seg); print(f"frase {c['sent']} toma {c['take']} nivel {l:.1f} dB -> ajuste {20*np.log10(g):+.1f} dB")
    v = np.concatenate(parts + [np.zeros((NTAIL * SR // FPS, 2))])
    sf.write("voz_mont.wav", v, SR)
    if getattr(conf, "VOZ_PURA", False): v = v.copy()
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voz_mont.wav", "-af",
                        "acompressor=threshold=-21dB:ratio=2.2:attack=12:release=160:makeup=1.5,loudnorm=I=-15:TP=-1.5:LRA=8", "-ar", str(SR), "voz_bus.wav"], check=True)
        v, _ = sf.read("voz_bus.wav")
    # mismo fondo para todo el video (ruido rosa muy bajo): el "aire" no cambia entre tomas
    rng = np.random.default_rng(3); wn = rng.standard_normal((len(v), 2)); X = np.fft.rfft(wn, axis=0); fr = np.fft.rfftfreq(len(v), 1 / SR)
    X /= np.sqrt(np.maximum(fr, 40))[:, None]; X[fr > 9000] *= 0.3; pk = np.fft.irfft(X, len(v), axis=0); pk /= np.sqrt((pk ** 2).mean())
    if not getattr(conf, 'VOZ_PURA', False): v = v + pk * 10 ** (-64 / 20)
    if BW and getattr(conf, "BW_VOZ", False):  # voz filtrada en B/N (desactivado: la voz no se modifica) la voz se apaga (filtrada), como en las referencias
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voz_bus.wav", "-af", "highpass=f=160,lowpass=f=2600,lowpass=f=3200", "-ar", str(SR), "voz_lp.wav"], check=True)
        lp, _ = sf.read("voz_lp.wav"); lp = lp[:len(v)]
        for a, b in BW:  # mismo volumen percibido que la voz normal
            i0, i1 = int(a * SR), min(len(v), int(b * SR))
            g = np.sqrt((v[i0:i1] ** 2).mean() / ((lp[i0:i1] ** 2).mean() + 1e-12)); lp[i0:i1 + int(0.1 * SR)] *= g * 1.05
        m = np.zeros(len(v)); r = int(0.06 * SR)
        for a, b in BW:
            i0, i1 = int(a * SR), min(len(v), int(b * SR)); m[i0:i1] = 1
            m[max(0, i0 - r):i0] = np.linspace(0, 1, i0 - max(0, i0 - r)); m[i1:i1 + r] = np.linspace(1, 0, len(m[i1:i1 + r]))
        v = v * (1 - m[:, None]) + lp * m[:, None]
    import sfx as S
    s = S.track(thin(SFX), len(v) / SR + 0.1, SR)[:len(v)]
    if len(s) < len(v): s = np.r_[s, np.zeros(len(v) - len(s))]
    mix = v + s[:, None] * conf.SFX_G
    pk = np.abs(mix).max()
    if pk > 0.97 and not getattr(conf, 'VOZ_PURA', False): mix *= 0.97 / pk
    sf.write("mix.wav", mix, SR); return "mix.wav"

def run_build():
    POST.clear(); OVL.clear(); BEH.clear(); MASKS.clear(); ELS.clear(); NOCAP.clear(); SFX.clear(); COVER.clear(); BLUR.clear(); BW.clear(); LEAK.clear(); FLASH.clear(); PUNCH.clear()
    global ENDCARD
    PIP.clear(); ENDCARD = None; conf.build(sys.modules[__name__]); ENDCARD = getattr(sys.modules[__name__], "ENDCARD", None)
    if ENDCARD is None and NTAIL > 0:   # la pantalla final entra sola al terminar la voz
        ENDCARD = NSPEECH / FPS
        if conf.CIERRE == "cta": fx(ENDCARD + 0.35, "sub")
    if BW and not getattr(conf, "PERMITIR_BN", False):   # este estilo no usa blanco y negro
        BW.clear(); aviso("el conf pedía blanco y negro: el estilo de titulares dinámicos no lo usa y se ignoró")

if __name__ == "__main__":
    run_build()
    if sys.argv[1] == "plan":
        for c in CLIPS: print(c["take"], f"{c['s0']:.2f}-{c['s1']:.2f}", "sent", c["sent"], "out", f"{c['f0']/FPS:.2f}")
        print("dur", NTOT / FPS)
        for i in range(len(conf.SENTS)): print(i, "%.2f-%.2f" % sent_range(i))
        print(" ".join(f"{w['w']}[{w['t']:.2f}]" for w in WORDS))
        print("sonidos:", " ".join(f"{n}[{t:.2f}]" for t, n in thin(SFX)) or "ninguno")
    elif sys.argv[1] == "test":
        os.makedirs("test", exist_ok=True)
        make_masks([int(float(s) * FPS) for s in sys.argv[2:] if need_mask(int(float(s) * FPS))])
        for s in sys.argv[2:]:
            n = int(float(s) * FPS); base, c = frame_at(n)
            compose(base, n, c).save(f"test/t_{float(s):06.2f}.jpg", quality=88)
    else:
        outp = sys.argv[1]
        need = [n for n in range(NSPEECH) if need_mask(n)]; print("mascaras", len(need), flush=True); make_masks(need)
        aud = build_audio(); tmp = outp + ".tmp.mp4"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", aud,
                                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
        n = 0
        for c in CLIPS:
            for fr in frames_of(c):
                enc.stdin.write(compose(fr, n, c).tobytes()); n += 1
                if n % 150 == 0: print("frame", n, "/", NTOT, flush=True)
        last = None
        while n < NTOT:
            enc.stdin.write(compose(None, n, None).tobytes()); n += 1
        enc.stdin.close(); enc.wait()
        if enc.returncode == 0: os.replace(tmp, outp); print("ok", outp)
        else: sys.exit("ffmpeg falló al codificar")
