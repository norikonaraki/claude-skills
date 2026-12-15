"""Mide los silencios reales de la voz (voice.wav) para poner los cortes de frase sin comerse palabras.
Uso: python3 <skill>/scripts/cortes.py a/voice.wav [desde] [hasta]
Imprime cada silencio >= 0.12 s (inicio-fin) y el centro sugerido para el corte. La transcripcion de whisper
suele ir ~0.2-0.3 s ADELANTADA: los cortes se deciden con esta lista, nunca solo con words.json."""
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); x = x.mean(1) if x.ndim > 1 else x
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else len(x) / sr
n = int(0.015 * sr); m = len(x) // n
e = 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)
thr = np.percentile(e, 10) + 10; sil = e < thr; k = 0
while k < m:
    if sil[k]:
        j = k
        while j < m and sil[j]: j += 1
        a, b = k * 0.015, j * 0.015
        if b - a >= 0.12 and t0 <= a <= t1: print(f"silencio {a:6.2f}-{b:6.2f}  ({b-a:.2f}s)  corte sugerido: fin frase {a+0.06:.2f} / inicio siguiente {b-0.10:.2f}")
        k = j
    else: k += 1
