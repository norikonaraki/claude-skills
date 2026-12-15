# Plantilla de conf.py para el modo dopamina. Cópiala a la carpeta del video como conf.py y cámbiala.
# El contenido es inventado y sirve de guía: sustituye frases, tiempos y textos por los del video real.
from fx import *
from gfx import *
import ui, kit

MARCA = "demo"                      # carpeta en marcas/
TAKES = {"a": dict(base="a/base.mp4", voice="a/voice.wav", asr="a/a.wav", words="a/words.json", zoom=1.0)}
ZCY = {"a": 740}                    # altura de la cara en la toma: centro de los zooms
CABEZA = 195                        # px del centro de la cara a la coronilla con zoom 1 (para letras detrás de la persona)
YCAP = 1310                         # altura de los subtítulos
CAPS = "caja"                       # "caja": MAYÚSCULAS con la palabra activa en una caja de acento (anuncio). "mini": mínimos y en claro (editorial, con YCAP≈1120). None: sin subtítulos
CIERRE = "cta"                      # "cta": pantalla oscura con llamado a la acción. "logo": logo animado. None: sin cierre
VOZ_PURA = True                     # la voz va tal cual, solo con ganancia fija en master.py
XFADE = 0.2                         # disolvencia entre frases con el mismo zoom; si cambia el zoom el motor corta en seco
WSHIFT = 0.28                       # cuánto se retrasan las palabras de whisper para que coincidan con la voz (medir con cortes.py)

# Una tupla por frase: (toma, inicio, fin, zoom). Inicio y fin salen de scripts/cortes.py: siempre en un silencio real.
SENTS = [
    ("a", 0.66, 5.50, 1.00),    # 0 gancho
    ("a", 6.12, 14.14, 1.00),   # 1 lista de requisitos
    ("a", 14.42, 18.30, 1.12),  # 2 remate (blanco y negro)
    ("a", 18.60, 24.80, 1.00),  # 3 presentación
    ("a", 25.10, 31.40, 1.06),  # 4 llamado a la acción
]
FIX = {}                            # {indice_de_frase: "texto completo corregido"} cuando whisper parte mal una frase
REPL = {}                           # {"palabra mal oída": "palabra correcta"}

def build(R):
    K = kit.Kit(R); sr = R.sent_range; cue = R.cue; fx = R.fx
    # 0  gancho: titular de dos líneas, sin subtítulos
    s, e = sr(0)
    K.titular("Solo 3 de cada 10", "LO LOGRAN", s, cue("logran", s) - 0.1, e - 0.3)
    fx(s + 0.05, "tick"); fx(cue("logran", s) - 0.05, "sub")
    # 1  tarjeta: cada fila se enciende cuando se nombra
    s, e = sr(1)
    rows = [("Primer requisito", cue("primero", s) - s), ("Segundo requisito", cue("segundo", s) - s), ("Tercer requisito", cue("tercero", s) - s)]
    K.card(lambda tl: ui.req_card(tl, rows, titulo="REQUISITOS"), s + 0.02, e - 0.3, y=1400)
    for _, t in rows: fx(s + t + 0.05, "tap")
    # 2  remate en blanco y negro: una frase corta, una sola vez por video, solo con subtítulos
    s, e = sr(2); R.BW.append((s, e))
    # 3  presentación: nombre de la marca con dos datos
    s, e = sr(3)
    K.card(lambda tl: ui.stats_card(tl, [(cue("años", s) - s, "10", "años", "De experiencia"), (cue("clientes", s) - s, "300", "clientes", "Atendidos")]), s + 0.05, e - 0.3)
    # frase con letras detrás (arriba) y delante (pecho) de la persona (necesita máscara):
    # K.frase_capas(s, e - 0.3, arriba=[("Llevo", "s", s), ("10 años", "k", cue("10", s))], abajo=[("haciendo esto", "b", cue("haciendo", s))])
    # b-roll detrás de la persona (necesita biblioteca y máscara):
    # K.bgv("video/broll/mi_clip.mp4", 1.0, s, e, focus=0.45)
    # 4  llamado a la acción: zoom de golpe y botón con clic
    s, e = sr(4)
    R.PUNCH.append((cue("agenda", s), e, 1.08))
    K.button(cue("botón", s) - 0.15, cue("agenda", s), e - 0.4)
