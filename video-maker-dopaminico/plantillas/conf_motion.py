# Plantilla de conf.py para el modo motion. Cópiala a la carpeta del video como conf.py y cámbiala.
# El contenido es inventado y sirve de guía. Todos los tiempos van en segundos del ORIGINAL.
# Ojo: un comentario con almohadilla en medio de una línea anula lo que sigue en esa línea.
MARCA="demo"
SRC="base.mp4"; VOICE="voice.wav"; ASR_WAV="a.wav"
NSRC=1560                      # último fotograma útil del original
CUTS=[117,265,447,628,787]     # fotogramas donde el original cambia de toma (de cortes.txt)
NUM={"3":1,"100":1}            # sílabas habladas de cifras, siglas y palabras en otro idioma
SEG=[(0.18,3.75,"Bienvenidos a la parte 3 de la serie."),
(4.24,8.60,"El error de empezar sin responder estas tres preguntas."),
(9.06,14.70,"Uno: ¿cuánto puedes invertir al mes sin apretarte?"),
(14.88,20.80,"Y hablo del costo completo: cuota, seguro, impuestos y mantenimiento."),
(21.32,25.90,"Ese número define todo lo demás."),
(26.50,33.40,"En tres semanas ya tienes un plan y sabes cuánto te falta."),
(34.00,40.20,"Comenta la palabra plan y te mando la guía."),
(40.60,51.80,"Así no pierdes meses probando cosas que no son para ti.")]
PAUSA=0.12; PAUSA_MARGEN=(0.04,0.06); VEL=1.08       # ritmo ágil: recorta silencios y acelera la voz sin cambiar el tono
ENCUADRES=[1.08,1.28,1.03,1.18,1.30,1.05,1.22,1.12]; ENC_MIN=60; XF=0   # encuadre distinto entre tramos, cortes secos
CAM=[(40.60,51.80,"push",1.05)]                      # acercamiento lento en el cierre, de corte a corte
BN=[(4.24,8.83)]; BOOM_GAIN=0.4                      # blanco y negro en el remate de alerta; BN=[] si no encaja
ZT=[26.50]; ZT_N=3                                   # transición de zoom con desenfoque en un cambio de sección
CIERRE="logo"                                        # logo animado al final; None para terminar sin cierre
YL=1100                                              # altura de la etiqueta de lista
def build():
    # 1 apertura: título arriba y tercio inferior con isotipo, nombre y rol
    t1=3.55; y=top("SERIE",[("CÓMO EMPEZAR",0.3)],0.2,t1,size=56,y=300); sub(y+2,cue("parte")-0.15,t1,"PARTE 3",WHITE); third(0.5,t1)
    # 2 gancho en blanco y negro, en dos jerarquías
    y=top(None,[("EL ERROR",4.3)],4.3,8.1,size=84,y=310); sub(y-10,cue("sin",6)-0.15,8.1,"EMPEZAR SIN RESPONDER 3 PREGUNTAS",WHITE)
    # 3 pregunta y lista: cada elemento entra cuando se nombra
    t0=9.1; t1=20.5; top("PREGUNTA 1",[("¿CUÁNTO PUEDES",cue("cuánto",9)-0.2),("INVERTIR AL MES?",cue("invertir")-0.15)],t0,t1,size=56,y=300)
    bhead("EL COSTO COMPLETO",YL,cue("costo",15)-0.2,t1)
    it(YL+106,cue("cuota")-0.2,t1,"Cuota",mark="check"); it(YL+192,cue("seguro")-0.2,t1,"Seguro",mark="check")
    it(YL+278,cue("impuestos")-0.2,t1,"Impuestos",mark="check"); it(YL+364,cue("mantenimiento")-0.2,t1,"Mantenimiento",mark="check",sfx="pop")
    # 4 tramo solo con subtítulos (21.32 a 25.90): no se registra nada
    # 5 gráfico animado: línea de tiempo con todos los puntos con texto
    t0=26.55; t1=33.0; top(None,[("EN 3 SEMANAS",t0)],t0,t1,size=60,y=310)
    timeline(t0+0.3,t1,[("HOY","Empiezas",t0+0.5),("SEMANA 3","Tienes tu plan",cue("plan",27)),("DESPUÉS","Sabes cuánto falta",cue("falta"))])
    # 6 llamado a la acción
    t0=34.05; t1=40.0; y=top(None,[("COMENTA “PLAN”",t0,C_HI)],t0,t1,size=64,y=310); sub(y+4,cue("guía")-0.3,t1,"Y TE MANDO LA GUÍA",WHITE,34)
    bpan.append((t0,t1)); pulse(t0+0.2,t1,CX,1250); els.append(El(icon("chat",104),CX-52,1198,t0+0.2,t1,dy=0,din=0.4,sfx="pop"))
