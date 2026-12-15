"""Crea la ficha de una marca nueva en marcas/<carpeta>/.
Uso: python3 <skill>/scripts/nueva_marca.py <carpeta> --nombre "NOMBRE" [--rol "ROL"] [--usuario @cuenta] [--acento "#FFD60A"]
        [--isotipo simbolo.png] [--logo logo_apilado.png] [--fuente-titulo F.ttf] [--fuente-texto F.ttf] [--fuente-apoyo F.ttf]
        [--fuente-ui Familia] [--cta "Toca el|BOTÓN DE ABAJO|y agenda tu llamada"] [--boton "Agendar llamada"]

Los PNG de isotipo y logo deben tener fondo transparente. El logo es la versión apilada para fondo oscuro: símbolo arriba y texto debajo.
Si no das logo, se genera uno provisional con la inicial y el nombre para poder trabajar; cámbialo por el real antes de entregar.
Las fuentes que indiques se copian a la carpeta de la marca. Sin fuentes, se usa Montserrat, que viene con el skill."""
import os, sys, shutil, argparse
from PIL import Image, ImageDraw, ImageFont
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(KIT, "fuentes")
ap = argparse.ArgumentParser(); ap.add_argument("carpeta"); ap.add_argument("--nombre", required=True)
for k, d in (("rol", ""), ("usuario", ""), ("acento", "#FFD60A"), ("isotipo", ""), ("logo", ""), ("fuente-titulo", ""), ("fuente-texto", ""), ("fuente-apoyo", ""),
             ("fuente-ui", "Montserrat"), ("cta", "Toca el|BOTÓN DE ABAJO|"), ("boton", "Agendar llamada"), ("nombre-corto", "")): ap.add_argument("--" + k, default=d)
ap.add_argument("--forzar", action="store_true"); A = ap.parse_args()
dst = os.path.join(KIT, "marcas", A.carpeta)
if os.path.exists(os.path.join(dst, "marca.py")) and not A.forzar: sys.exit(f"Ya existe {dst}. Usa --forzar para reescribirla.")
os.makedirs(dst, exist_ok=True)
h = A.acento.lstrip("#"); acento = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def copia(src, nombre=None):
    if not src: return None
    if not os.path.isfile(src): sys.exit(f"No existe {src}")
    n = nombre or os.path.basename(src)
    if os.path.abspath(src) != os.path.abspath(os.path.join(dst, n)): shutil.copyfile(src, os.path.join(dst, n))
    return n
ft = copia(A.fuente_titulo) or "Montserrat-Black.ttf"; fx_ = copia(A.fuente_texto) or "Montserrat-SemiBold.ttf"; fa = copia(A.fuente_apoyo) or "Montserrat-ExtraBoldItalic.ttf"
def fnt(n, s): return ImageFont.truetype(os.path.join(F, n), s)
def spaced(d, xy, txt, font, fill, track):
    x, y = xy
    for ch in txt: d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + track
def width(txt, font, track): d = ImageDraw.Draw(Image.new("L", (4, 4))); return sum(d.textlength(c, font=font) + track for c in txt) - track
def iso_provisional(S=600):
    im = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = S // 12
    d.ellipse([w, w, 2 * S - w, 2 * S - w], outline=acento + (255,), width=w)
    f = fnt("Montserrat-Black.ttf", int(S * 1.05)); ch = A.nombre.strip()[0].upper(); bb = d.textbbox((0, 0), ch, font=f)
    d.text((S - (bb[0] + bb[2]) / 2, S - (bb[1] + bb[3]) / 2), ch, font=f, fill=acento + (255,)); return im.resize((S, S), Image.LANCZOS)
iso = copia(A.isotipo, "iso.png")
if not iso: iso_provisional().save(os.path.join(dst, "iso.png")); iso = "iso.png"; print("isotipo provisional generado")
logo = copia(A.logo, "logo_stack.png")
if not logo:
    I = Image.open(os.path.join(dst, "iso.png")).convert("RGBA").resize((420, 420), Image.LANCZOS)
    f1 = fnt("Montserrat-Black.ttf", 96); f2 = fnt("Montserrat-SemiBold.ttf", 40); n = A.nombre.upper(); r = A.rol.upper()
    w1 = width(n, f1, 10); w2 = width(r, f2, 12) if r else 0; Wd = int(max(420, w1, w2)) + 80
    im = Image.new("RGBA", (Wd, 420 + 90 + 130 + (110 if r else 0)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); im.alpha_composite(I, ((Wd - 420) // 2, 0))
    spaced(d, ((Wd - w1) / 2, 420 + 70), n, f1, (255, 255, 255, 255), 10)
    if r: spaced(d, ((Wd - w2) / 2, 420 + 70 + 150), r, f2, acento + (255,), 12)
    im.save(os.path.join(dst, "logo_stack.png")); logo = "logo_stack.png"; print("logo provisional generado")
c = (A.cta.split("|") + ["", "", ""])[:3]
open(os.path.join(dst, "marca.py"), "w", encoding="utf-8").write(f'''# Ficha de marca. Se usa con MARCA="{A.carpeta}" en conf.py. Las fuentes y los PNG van en esta misma carpeta
# (las fuentes también se buscan en fuentes/ del skill).
MARCA = dict(
    nombre={A.nombre.upper()!r},              # como aparece en la presentación (tercio inferior, tarjetas)
    nombre_corto={(A.nombre_corto or A.nombre.title().split()[0])!r},        # para frases como "Tú y ..."
    rol={A.rol.upper()!r},
    usuario={A.usuario!r},              # se muestra bajo el logo final; vacío para no mostrarlo
    acento={acento!r},              # títulos, gráficos, íconos, palabra activa de los subtítulos
    claro=(255, 255, 255),              # texto principal sobre video
    gris=(222, 222, 222),
    oscuro=(10, 10, 11),                # fondo de los cierres
    # --- otros campos de la ficha (no los usan los titulares) ---
    fuente_titulo={ft!r},   # título, se usa en mayúsculas
    titulo_trazo=0,                     # engrosado en px para fuentes finas; 0 si la fuente ya es gruesa
    fuente_apoyo={fa!r},    # línea de apoyo o palabra clave
    peso_apoyo=600,                     # solo si la fuente es variable
    fuente_texto={fx_!r},    # listas, etiquetas y subtítulos
    # --- titulares y cierres ---
    fuente_ui={A.fuente_ui!r},             # familia sans de tarjetas, titulares y subtítulos: busca <familia>-Black/Bold/Medium/Regular (.otf o .ttf)
    cta_1={c[0]!r}, cta_2={c[1]!r}, cta_3={c[2]!r},   # pantalla final de anuncio (CIERRE="cta")
    boton={A.boton!r},            # texto del botón animado
    # --- logo y portada ---
    isotipo={iso!r},                  # símbolo solo, fondo transparente
    logo={logo!r},              # logo apilado para fondo oscuro, fondo transparente
    portada_color=(255, 255, 255),
    portada_fuente="Montserrat-ExtraBold.ttf",
    portada_estrechar=0.9,
)
''')
print("marca creada en", dst)
