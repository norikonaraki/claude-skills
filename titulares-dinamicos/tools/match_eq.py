# Igualacion espectral: filtra la toma B para que su espectro promedio de voz coincida con el de la toma A.
import numpy as np, soundfile as sf, sys
ref_p, src_p, out_p = sys.argv[1:4]
r, sr = sf.read(ref_p); s, sr2 = sf.read(src_p); assert sr == sr2
rm = r.mean(1) if r.ndim > 1 else r; smo = s.mean(1) if s.ndim > 1 else s
N = 8192
def ltas(x):
    acc = np.zeros(N // 2 + 1); k = 0; w = np.hanning(N)
    for i in range(0, len(x) - N, N // 2):
        f = x[i:i + N]
        if np.sqrt((f ** 2).mean()) < 0.02: continue   # solo tramos con voz
        acc += np.abs(np.fft.rfft(f * w)) ** 2; k += 1
    return acc / max(k, 1)
A, B = ltas(rm), ltas(smo); f = np.fft.rfftfreq(N, 1 / sr)
def smooth(S, frac=1/6):  # suavizado en fraccion de octava
    out = np.zeros_like(S)
    for i, fc in enumerate(f):
        lo, hi = fc * 2 ** (-frac / 2), fc * 2 ** (frac / 2); m = (f >= lo) & (f <= hi)
        out[i] = S[m].mean() if m.any() else S[i]
    return out
g = 10 * np.log10(smooth(A) + 1e-20) - 10 * np.log10(smooth(B) + 1e-20)
g -= np.median(g[(f > 300) & (f < 3000)])           # sin cambio de volumen global
g = np.clip(g, -8, 8); g[f < 70] = np.minimum(g[f < 70], 0); g[f > 15000] = np.minimum(g[f > 15000], 0)
for fc in (500, 1000, 2000, 4000, 8000, 12000): print(f"{fc:6d} Hz {np.interp(fc, f, g):+5.1f} dB")
# FIR de fase lineal
H = 10 ** (g / 20); h = np.fft.irfft(H); h = np.roll(h, N // 2) * np.hanning(N)
def conv(x):
    L = len(x) + N - 1; n = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[N // 2:N // 2 + len(x)]; return y
y = np.stack([conv(s[:, c]) for c in range(s.shape[1])], 1) if s.ndim > 1 else conv(s)
sf.write(out_p, y, sr)
