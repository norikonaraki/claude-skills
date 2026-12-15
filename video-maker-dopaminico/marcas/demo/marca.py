# Ficha de marca. Se usa con MARCA="demo" en conf.py. Las fuentes y los PNG van en esta misma carpeta
# (las fuentes también se buscan en fuentes/ del skill).
MARCA = dict(
    nombre='MARCA DEMO',              # como aparece en la presentación (tercio inferior, tarjetas)
    nombre_corto='Marca',        # para frases como "Tú y ..."
    rol='TU ROL O ESLOGAN',
    usuario='@tumarca',              # se muestra bajo el logo final; vacío para no mostrarlo
    acento=(255, 214, 10),              # títulos, gráficos, íconos, palabra activa de los subtítulos
    claro=(255, 255, 255),              # texto principal sobre video
    gris=(222, 222, 222),
    oscuro=(10, 10, 11),                # fondo de los cierres
    # --- modo motion ---
    fuente_titulo='Montserrat-Black.ttf',   # título, se usa en mayúsculas
    titulo_trazo=0,                     # engrosado en px para fuentes finas; 0 si la fuente ya es gruesa
    fuente_apoyo='Fraunces-Italic.ttf',    # línea de apoyo o palabra clave
    peso_apoyo=600,                     # solo si la fuente es variable
    fuente_texto='Jost.ttf',    # listas, etiquetas y subtítulos
    # --- modo dopamina ---
    fuente_ui='Montserrat',             # familia sans de tarjetas, titulares y subtítulos: busca <familia>-Black/Bold/Medium/Regular (.otf o .ttf)
    cta_1='Toca el', cta_2='BOTÓN DE ABAJO', cta_3='y agenda tu llamada',   # pantalla final de anuncio (CIERRE="cta")
    boton='Agendar llamada',            # texto del botón animado
    # --- logo y portada ---
    isotipo='iso.png',                  # símbolo solo, fondo transparente
    logo='logo_stack.png',              # logo apilado para fondo oscuro, fondo transparente
    portada_color=(255, 255, 255),
    portada_fuente="Montserrat-ExtraBold.ttf",
    portada_estrechar=0.9,
)
