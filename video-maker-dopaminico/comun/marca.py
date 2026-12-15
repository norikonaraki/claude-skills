"""Ficha de marca compartida por los dos modos (dopamina y motion).
Cada marca es una carpeta en marcas/<nombre>/ con marca.py, sus fuentes y su logo.
La marca se elige con MARCA="<nombre>" en conf.py o con la variable de entorno MARCA."""
import os, re
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES = os.path.join(KIT, "fuentes")
BASE = dict(
    nombre="TU MARCA", nombre_corto="", rol="", usuario="",
    acento=(255, 214, 10), claro=(255, 255, 255), gris=(222, 222, 222), oscuro=(10, 10, 11),
    fuente_titulo="Montserrat-Black.ttf", titulo_trazo=0,
    fuente_apoyo="Montserrat-ExtraBoldItalic.ttf", peso_apoyo=600,
    fuente_texto="Montserrat-SemiBold.ttf",
    fuente_ui="Montserrat",
    isotipo="iso.png", logo="logo_stack.png",
    portada_color=(255, 255, 255), portada_fuente="Montserrat-ExtraBold.ttf", portada_estrechar=0.9,
    cta_1="Toca el", cta_2="BOTÓN DE ABAJO", cta_3="", boton="Agendar llamada",
)
def nombre_desde_conf(conf_path="conf.py"):
    if os.environ.get("MARCA"): return os.environ["MARCA"]
    try:
        m = re.search(r'^MARCA\s*=\s*["\']([^"\']+)["\']', open(conf_path, encoding="utf-8").read(), re.M)
        if m: return m.group(1)
    except OSError: pass
    return "demo"
def cargar(nombre=None, conf_path="conf.py"):
    """Devuelve (ficha, carpeta). Las claves que falten en marca.py toman el valor de BASE."""
    nombre = nombre or nombre_desde_conf(conf_path)
    bdir = os.path.join(KIT, "marcas", nombre)
    if not os.path.isfile(os.path.join(bdir, "marca.py")):
        raise FileNotFoundError(f"No existe la marca '{nombre}' en {os.path.join(KIT, 'marcas')}. Créala con scripts/nueva_marca.py")
    ns = {}; exec(open(os.path.join(bdir, "marca.py"), encoding="utf-8").read(), ns)
    br = dict(BASE); br.update(ns["MARCA"])
    for k in ("acento", "claro", "gris", "oscuro", "portada_color"): br[k] = tuple(br[k])
    if not br["nombre_corto"]: br["nombre_corto"] = br["nombre"].title().split()[0]
    return br, bdir
def ruta_fuente(archivo, bdir):
    """Busca una fuente primero en la carpeta de la marca y luego en fuentes/ del kit."""
    for d in (bdir, FUENTES):
        p = os.path.join(d, archivo)
        if os.path.isfile(p): return p
    raise FileNotFoundError(f"Falta la fuente {archivo}: cópiala en {bdir} o en {FUENTES}")
def con_peso(fuente, peso):
    """Fija el eje de peso en fuentes variables y deja los demás ejes en su valor por defecto. En fuentes fijas no hace nada."""
    try: fuente.set_variation_by_axes([peso if a["name"] in (b"Weight", "Weight") else a["default"] for a in fuente.get_variation_axes()])
    except Exception: pass
    return fuente
