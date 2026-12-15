# Efectos de sonido sintetizados (sin librerias externas)
import numpy as np
def track(events, dur, sr=48000):
    rng = np.random.default_rng(7); out = np.zeros(int(dur * sr) + sr)
    def ex(n, tau): return np.exp(-np.arange(n) / (tau * sr))
    def bp_noise(n, f0, f1, q=0.9):
        x = rng.standard_normal(n); y = np.zeros(n); f = np.linspace(f0, f1, n); b1 = b2 = 0.0
        for i in range(n):
            w = 2 * np.sin(np.pi * f[i] / sr); b1 += w * b2; hp = x[i] - b1 - q * b2; b2 += w * hp; y[i] = b2
        return y / (np.abs(y).max() + 1e-9)
    def whoosh(d=0.38, g=0.10):
        n = int(d * sr); e = np.sin(np.linspace(0, np.pi, n)) ** 2.0; return bp_noise(n, 400, 3200) * e * g
    def swoosh():  # entrada de foto
        n = int(0.28 * sr); e = (np.linspace(0, 1, n) ** 2) * ex(n, 0.5)[::-1] * np.sin(np.linspace(0, np.pi, n)); return bp_noise(n, 900, 4200) * e * 0.08
    def pop():
        n = int(0.14 * sr); t = np.arange(n) / sr; f = 520 + 700 * (1 - np.exp(-t / 0.018)); return np.sin(2 * np.pi * np.cumsum(f) / sr) * ex(n, 0.03) * 0.16
    def ding():
        n = int(0.7 * sr); t = np.arange(n) / sr; y = sum(np.sin(2 * np.pi * f * t) * g for f, g in [(1568, 1), (2349, 0.5), (3136, 0.25)]); return y * ex(n, 0.18) * 0.07
    def roll(d=0.8):
        y = np.zeros(int((d + 0.1) * sr)); nk = int(d / 0.055); m = int(0.012 * sr); tt = np.arange(m) / sr
        for k in range(nk):
            t = d * (1 - (1 - k / nk) ** (1 / 3)); w = (np.diff(rng.standard_normal(m + 1)) * np.exp(-tt / 0.0015) * 0.6 + np.sin(2 * np.pi * 3100 * tt) * np.exp(-tt / 0.002) * 0.4) * 0.07
            i = int(t * sr); y[i:i + m] += w
        return y
    def thud():
        n = int(0.45 * sr); t = np.arange(n) / sr; f = 72 - 26 * (1 - np.exp(-t / 0.05)); y = np.sin(2 * np.pi * np.cumsum(f) / sr) * ex(n, 0.11); y[:150] *= np.linspace(0, 1, 150); return y * 0.30
    def boom():
        n = int(1.1 * sr); t = np.arange(n) / sr; f = 42 + 70 * np.exp(-t / 0.045); y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.32); y[:150] *= np.linspace(0, 1, 150)
        c = rng.standard_normal(int(0.03 * sr)) * np.exp(-np.arange(int(0.03 * sr)) / (0.006 * sr)); y[:len(c)] += c * 0.25; return y * 0.28
    def riser():  # sube antes del destello
        n = int(0.5 * sr); e = np.linspace(0, 1, n) ** 2.5; return bp_noise(n, 600, 5000) * e * 0.07
    def click():
        n = int(0.03 * sr); return rng.standard_normal(n) * ex(n, 0.003) * 0.12
    def lp(x, a=0.15):
        y = np.zeros_like(x); acc = 0.0
        for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
        return y
    def tick():  # clic de interfaz, seco y corto
        n = int(0.05 * sr); t = np.arange(n) / sr
        y = np.sin(2 * np.pi * 2300 * t) * ex(n, 0.006) * 0.5 + rng.standard_normal(n) * ex(n, 0.0025) * 0.35
        return y * 0.10
    def tap():  # clic de raton: pulsar y soltar
        y = np.zeros(int(0.12 * sr)); c = tick() * 1.3; y[:len(c)] += c; i = int(0.07 * sr); y[i:i + len(c)] += c * 0.6; return y
    def air():  # aire corto para la entrada de texto
        n = int(0.22 * sr); e = np.sin(np.linspace(0, np.pi, n)) ** 3; return bp_noise(n, 1800, 5200, 1.2) * e * 0.045
    def sub():  # golpe grave suave bajo palabras grandes
        n = int(0.5 * sr); t = np.arange(n) / sr; f = 48 + 40 * np.exp(-t / 0.03); y = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.16); y[:200] *= np.linspace(0, 1, 200); return y * 0.22
    def glint():  # brillo fino para cifras doradas
        n = int(0.4 * sr); t = np.arange(n) / sr
        y = sum(np.sin(2 * np.pi * f * t) * g for f, g in [(2637, 1), (3951, 0.45), (5274, 0.2)]) * ex(n, 0.09)
        y[:100] *= np.linspace(0, 1, 100); return y * 0.025
    def typing(k=7):
        y = np.zeros(int(0.5 * sr)); tt = 0.0
        for j in range(k):
            c = tick() * (0.6 + 0.3 * rng.random()); i = int(tt * sr); y[i:i + len(c)] += c[:len(y) - i]; tt += 0.045 + 0.03 * rng.random()
        return y
    def swish():  # transicion corta, que termina antes de la voz
        n = int(0.26 * sr); e = (np.linspace(0, 1, n) ** 2.2) * np.r_[np.ones(n - int(0.05 * sr)), np.linspace(1, 0, int(0.05 * sr))]; return bp_noise(n, 700, 6000) * e * 0.07
    def chime():  # 'aprobado': dos notas de campana que suben, suaves y brillantes
        n = int(1.1 * sr); t = np.arange(n) / sr; y = np.zeros(n)
        for t0, f in [(0.0, 1318.5), (0.11, 1975.5)]:
            i = int(t0 * sr); tt = t[:n - i]
            y[i:] += sum(np.sin(2 * np.pi * f * k * tt) * g for k, g in [(1, 1), (2, 0.28), (3, 0.08)]) * np.exp(-tt / 0.32) * (1 - np.exp(-tt / 0.004))
        return y * 0.075
    lib = dict(chime=chime(), trans=swish(), tick=tick(), tap=tap(), air=air(), sub=sub(), glint=glint(), typing=typing(), swish=swish(), whoosh=whoosh(), swoosh=swoosh(), pop=pop(), ding=ding(), roll=roll(), thud=thud(), boom=boom(), riser=riser(), click=click())
    import os, glob, soundfile as _sf
    for p in glob.glob(os.path.join(os.getcwd(), "sfx_lib", "*.wav")):   # sonidos propios: wav mono a 48 kHz en sfx_lib/ dentro de la carpeta del video
        x = _sf.read(p)[0]; lib[os.path.basename(p)[:-4]] = x.mean(1) if x.ndim > 1 else x
    for t, name in events:
        w = lib[name]; i = int(max(0, t) * sr)
        if i < len(out): out[i:i + len(w)] += w[:len(out) - i]
    return out[:int(dur * sr)]
