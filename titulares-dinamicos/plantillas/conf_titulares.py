# Plantilla para titulares dinámicos. Cópiala a la carpeta de proyecto (proyectos/<nombre>/ dentro del skill) con el nombre conf.py y cámbiala.
# El contenido es inventado y sirve de guía: sustituye frases, tiempos y textos por los del video real.
# Modo por defecto: TODO el texto del video va en formato titular, encadenado de principio a fin, sin letras simples.
from fx import *
from gfx import *
import ui, kit

MARCA = "demo"                      # carpeta en marcas/
TAKES = {"a": dict(base="a/base.mp4", voice="a/voice.wav", asr="a/a.wav", words="a/words.json", zoom=1.0)}
ZCY = {"a": 740}                    # altura del centro de la cara en la toma (medir en un fotograma)
CABEZA = 195                        # px del centro de la cara a la coronilla con zoom 1 (medir en un fotograma o en masks/)
MARGEN_X = 90                       # margen lateral seguro en px (las redes recortan los lados)
CAPS = None                         # sin letras simples: el texto entero va en titulares. "mini" solo si el usuario pide subtítulos
YCAP = 1310                         # altura de las letras simples (solo se usa con CAPS="mini")
CIERRE = None                       # "logo": logo animado al final. "cta": pantalla de llamado a la acción. None: sin cierre
WSHIFT = 0.0                        # segundos que se retrasan las palabras de whisper para que coincidan con la voz (medir con cortes.py)

# Una tupla por frase: (toma, inicio, fin, zoom). Inicio y fin salen de scripts/cortes.py: siempre en un silencio real,
# nunca entre dos palabras dichas de corrido (compruébalo con la energía de a/voice.wav).
SENTS = [
    ("a", 0.66, 5.50, 1.00),    # 0 Solo tres de cada diez personas que empiezan lo logran.
    ("a", 6.12, 14.14, 1.00),   # 1 Tienes que vender cada semana y cobrar a tiempo.
    ("a", 14.42, 18.30, 1.12),  # 2 y casi nadie te lo dice a tiempo.
    ("a", 18.60, 24.80, 1.00),  # 3 Hola, soy Marca Demo y llevo diez años haciendo esto.
    ("a", 25.10, 31.40, 1.06),  # 4 Escríbeme hoy y empezamos.
]
FIX = {}                            # {indice_de_frase: "texto completo corregido"}
REPL = {}                           # {"palabra mal oída": "palabra correcta"}

# Titulares: TODAS las frases llevan, encadenados (cada uno sale cuando entra el siguiente de la misma frase).
# Uno cada 2 o 2.5 s; una frase larga se parte en 2 o 3 titulares. El texto sigue lo dicho: se puede omitir alguna palabra, nunca inventar.
# Línea: (texto, estilo, palabra hablada que la hace entrar, corrimiento opcional de -1 a 1). De arriba hacia abajo.
# El motor rota la zona (partido, lado_der, pecho, arriba, lado_izq…) y nunca repite la misma dos veces seguidas;
# zona="partido"|"arriba"|"pecho"|"lado_izq"|"lado_der" la fija solo si un titular queda mal.
# Estilos: "xs" mínima, "s" pequeña, "b" grande gruesa, "k" cursiva en acento, "kc" cursiva en claro, "kf" cursiva delante.
# Una sola cursiva por titular; las cifras van en "b" o "k".
TITULARES = [
    # 0
    dict(frase=0, lineas=[("Solo", "s", "solo", -0.7), ("3 de cada 10", "k", "tres"), ("personas", "b", "personas")]),
    dict(frase=0, lineas=[("que empiezan", "s", "que", -0.4), ("lo", "xs", "lo", -0.8), ("logran", "b", "logran")]),
    # 1
    dict(frase=1, lineas=[("Tienes que", "s", "tienes"), ("vender", "b", "vender"), ("cada semana", "k", "cada")]),
    dict(frase=1, lineas=[("y cobrar", "s", "y"), ("a tiempo", "k", "a")]),
    # 2
    dict(frase=2, lineas=[("y casi", "s", "y", -0.5), ("nadie", "b", "nadie"), ("te lo dice", "xs", "te", -0.6), ("a tiempo", "k", "tiempo")]),
    # 3
    dict(frase=3, lineas=[("Hola, soy", "s", "hola", -0.5), ("Marca Demo", "k", "marca")]),
    dict(frase=3, lineas=[("y llevo", "s", "y"), ("10 años", "b", "diez"), ("haciendo esto", "xs", "haciendo", 0.5)]),
    # 4
    dict(frase=4, lineas=[("Escríbeme", "k", "escríbeme"), ("hoy", "b", "hoy")], oscurecer=0),
]

def build(R):
    kit.titulares(R, TITULARES)
    # R.PUNCH.append((R.cue("hoy", R.sent_range(4)[0]), R.sent_range(4)[1], 1.08))   # zoom de golpe desde una palabra
