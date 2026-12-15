"""Motor del modo motion: títulos, listas, gráficos animados, encuadres, blanco y negro, cierre con logo.
Se ejecuta dentro de la carpeta del video (donde está conf.py):
     python3 <skill>/motion/render.py test 6.5 13.6 ...   fotogramas de prueba t_<segundo>.jpg (segundos del ORIGINAL)
     python3 <skill>/motion/render.py logo                secuencia del cierre con logo en logo_seq.jpg
     python3 <skill>/motion/render.py salida_v1.mp4       render completo
"""
import sys, json, re, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
_CONF=os.environ.get("CONF","conf")+".py"
exec(open(_CONF,encoding="utf-8").read())   # conf.py del video: MARCA, SRC, VOICE, ASR_WAV, SEG, NUM, REM, CUTS, NSRC, CAM y build()
W,H,FPS=1080,1920,30; ZB=globals().get("ZB",1.08)
MOTOR=os.path.dirname(os.path.abspath(__file__)); KIT=os.path.dirname(MOTOR); sys.path.insert(0,os.path.join(KIT,"comun"))
import marca as _marca, logo_cierre as _logo_cierre
BR,BDIR=_marca.cargar(globals().get("MARCA"),_CONF)
NUM=globals().get("NUM",{}); REM=globals().get("REM",[]); CUTS=globals().get("CUTS",[])
GOLD=tuple(BR["acento"]); WHITE=tuple(BR["claro"]); GRAY=tuple(BR["gris"]); C_LAB=C_HI=C_GFX=GOLD; TRAZO=BR.get("titulo_trazo",2)
if globals().get("PAUSA"):   # recorte de silencios por energia, tambien dentro de las frases (reemplaza a REM)
    import soundfile as _sf
    _a,_s=_sf.read(ASR_WAV,dtype="float32"); _h=int(_s*0.02)
    _db=20*np.log10(np.array([np.sqrt(np.mean(_a[i:i+_h]**2)+1e-12) for i in range(0,len(_a)-_h,_h)]))
    _thr=np.percentile(_db,95)-globals().get("PAUSA_DB",28); _runs=[]; _st=None
    for _i,_v in enumerate(list(_db<_thr)+[False]):
        if _v and _st is None: _st=_i
        if not _v and _st is not None: _runs.append((_st*0.02,_i*0.02)); _st=None
    _pre,_post=globals().get("PAUSA_MARGEN",(0.05,0.08))   # respiro tras la ultima palabra / antes de la siguiente
    REM=[(int(round((a_+(_pre if a_>0.01 else 0))*30)),min(NSRC,int(round((b_-_post)*30)))) for a_,b_ in _runs if b_-a_>=PAUSA and a_*30<NSRC]
    REM=[(fa,fb) for fa,fb in REM if fb>fa and fb<NSRC-2]   # el ultimo silencio antes del final no se toca: la ultima palabra termina entera
    print("pausas recortadas",len(REM),round(sum(fb-fa for fa,fb in REM)/30,2),"s")
def M(t): return t-sum(max(0,min(t,fb/30)-fa/30) for fa,fb in REM)
_removed=set()
for fa,fb in REM: _removed.update(range(fa,fb))
KEEP=[j for j in range(NSRC) if j not in _removed]; _kidx={j:i for i,j in enumerate(KEEP)}
OUTCUTS=sorted(set([i for i,j in enumerate(KEEP) if i>0 and KEEP[i-1]!=j-1]+[_kidx[c] for c in CUTS if c in _kidx]))
_WT={"Light":300,"Regular":400,"Medium":500,"SemiBold":600,"Bold":700}
_peso=_marca.con_peso; _rf=lambda k: _marca.ruta_fuente(BR[k],BDIR)
def jost(size,wt="Regular"): return _peso(ImageFont.truetype(_rf("fuente_texto"),size),_WT.get(wt,400))   # fuente de texto de la marca (listas, etiquetas, subtítulos)
def abo(size): return ImageFont.truetype(_rf("fuente_titulo"),size)                                          # fuente de título de la marca
def fra(size,w=None): return _peso(ImageFont.truetype(_rf("fuente_apoyo"),size),w or BR.get("peso_apoyo",500))  # fuente de apoyo de la marca
f_texto,f_titulo,f_apoyo=jost,abo,fra
def text(runs,font,track=0,stroke=0,shadow=0):
    d=ImageDraw.Draw(Image.new("RGBA",(4,4))); x=0; pos=[]
    for s,c in runs:
        for ch in s:
            pos.append((ch,c,x)); x+=d.textlength(ch,font=font)+track
    x-=track
    asc,desc=font.getmetrics(); pad=14+shadow*2; im=Image.new("RGBA",(int(x)+pad*2,asc+desc+pad*2),(0,0,0,0))
    if shadow:
        sh=Image.new("RGBA",im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
        for ch,c,px in pos: ds.text((pad+px,pad+2),ch,font=font,fill=(0,0,0,215),stroke_width=stroke+1,stroke_fill=(0,0,0,215))
        im=sh.filter(ImageFilter.GaussianBlur(shadow))
    dd=ImageDraw.Draw(im)
    for ch,c,px in pos: dd.text((pad+px,pad),ch,font=font,fill=c+(255,),stroke_width=stroke,stroke_fill=c+(255,))
    f0=next((ch for ch,_,_ in pos if ch.strip()),'H'); im.info['pad']=pad; im.info['ink_l']=pad+font.getbbox(f0)[0]-stroke; im.info['tw']=x
    return im
def capm(font,stroke=0):
    im=Image.new("L",(400,400),0); ImageDraw.Draw(im).text((80,80),"H",font=font,fill=255,stroke_width=stroke); l,t,r,b=im.getbbox(); return t-80,b-80
def xmid(font):
    im=Image.new("L",(400,400),0); ImageDraw.Draw(im).text((80,80),"x",font=font,fill=255); l,t,r,b=im.getbbox(); return (t+b)/2-80
def ease(p): p=min(1,max(0,p)); return 1-(1-p)**3
# ---------- tiempos por palabra ----------
import soundfile as sf
def wt(w):
    k=re.sub(r"[^\wáéíóúñü,%$-]","",w.lower()).strip(",")
    if k in NUM: return NUM[k]+0.5
    return max(1,len(re.findall(r"[aeiouáéíóúü]+",k)))+0.5
_x,_sr=sf.read(ASR_WAV,dtype="float32"); _hop=int(_sr*0.02)
_rms=np.array([np.sqrt(np.mean(_x[i:i+_hop]**2)+1e-12) for i in range(0,len(_x)-_hop,_hop)])
def _pauses(a,b):
    i0,i1=int(a/0.02),int(b/0.02); seg=_rms[i0:i1]; th=np.median(seg)*0.10; out=[]; run=None
    for i,v in enumerate(seg):
        if v<th: run=i if run is None else run
        else:
            if run is not None and i-run>=6 and run>3: out.append(((run+i)/2*0.02+a,(i-run)*0.02))
            run=None
    return out
words=[]
for a,b,txt in SEG:
    ws=txt.split(); Wt=np.array([wt(w) for w in ws]); cum=np.concatenate([[0],np.cumsum(Wt)]); tot=cum[-1]
    pred=lambda k: a+(b-a)*cum[k]/tot
    punct=[i+1 for i,w in enumerate(ws[:-1]) if w[-1] in ",?;:."]; anchors={0:a,len(ws):b}
    for pt,dur in sorted(_pauses(a,b),key=lambda p:-p[1])[:len(punct)]:
        if not punct: break
        k=min(punct,key=lambda k:abs(pred(k)-pt))
        if abs(pred(k)-pt)<1.2 and k not in anchors: anchors[k]=pt
    ks=sorted(anchors)
    for k0,k1 in zip(ks,ks[1:]):
        ta,tb=anchors[k0],anchors[k1]
        if k0!=0: ta+=0.06
        if k1!=len(ws): tb-=0.06
        c0=cum[k0]; span=cum[k1]-c0
        for i in range(k0,k1): words.append([ws[i],float(ta+(tb-ta)*(cum[i]-c0)/span),float(ta+(tb-ta)*(cum[i+1]-c0)/span)])
    words[-1].append("EOS")
def cue(w,after=0,n=1):
    k=0
    for t,a,b,*_ in words:
        if a>=after and re.sub(r"[^\wáéíóúñ%$,]","",t.lower()).strip(",")==w:
            k+=1
            if k==n: return a
    raise KeyError(w)
# ---------- subtitulos ----------
chunks=[]; cur=[]
def flush():
    global cur
    if cur: chunks.append(cur); cur=[]
for w in words:
    cur.append(w); L=len(" ".join(x[0] for x in cur))
    if w[0][-1] in ",.?;:" or len(w)>3 or L>=18 or len(cur)>=4: flush()
flush(); m=[]
for c in chunks:
    if m and len(c)==1 and len(c[0][0])<=6 and len(" ".join(x[0] for x in m[-1]))<15 and m[-1][-1][0][-1] not in ",.?;:" : m[-1]=m[-1]+c
    else: m.append(c)
chunks=m; CF=jost(56,"Medium"); caps=[]
for i,c in enumerate(chunks):
    runs=[(t.rstrip(",.;:")+(" " if j<len(c)-1 else ""),WHITE) for j,(t,a,b,*_) in enumerate(c)]
    end=c[-1][2]
    if i+1<len(chunks) and chunks[i+1][0][1]-end<0.35: end=chunks[i+1][0][1]
    else: end+=0.15
    caps.append((c[0][1],end,runs))
_capcache={}
def cap_img(i):
    if i not in _capcache: _capcache.clear(); _capcache[i]=text(caps[i][2],CF,0,0,shadow=11)
    return _capcache[i]
CAPY=1470
# ---------- elementos ----------
SFX=[]
class El:
    def __init__(s,im,x,y,t0,t1,dx=0,dy=24,din=0.4,dout=0.3,anchor="l",wipe=False,sfx=None):
        s.im=im; s.x=(x-im.info.get('pad',14)-im.info.get('tw',im.width-28)/2) if anchor=="c" else x-im.info.get('ink_l',14)
        s.y=y-im.info.get('pad',14); s.t0=(0 if t0<=0.01 else M(t0)); s.t1=M(t1); s.dx=dx; s.dy=dy; s.din=din; s.dout=dout; s.wipe=wipe
        if sfx: SFX.append((s.t0,sfx))
    def draw(s,canvas,t):
        if t<s.t0 or t>s.t1+s.dout: return
        p=ease((t-s.t0)/s.din); a=p; im=s.im
        if s.wipe:
            a=1.0
            if p<0.999: im=im.crop((0,0,max(1,int(14+(im.width-14)*p)),im.height))
            dx=dy=0
        else: dx=s.dx*(1-p); dy=s.dy*(1-p)
        if t>s.t1: a=1-ease((t-s.t1)/s.dout)
        if a<0.999:
            im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*a)))
        canvas.alpha_composite(im,(int(s.x+dx),int(s.y+dy)))
def rule(w,h=3,c=None):
    c=c or C_LAB
    im=Image.new("RGBA",(w+28,h+28),(0,0,0,0)); ImageDraw.Draw(im).rectangle([14,14,14+w,14+h],fill=c+(255,)); im.info['tw']=w; return im
els=[]; tpan=[]; bpan=[]; nocap=[]
X=96; CX=W//2
LAB=jost(27,"Medium")
def label(s,c=None,size=33): return text([(s,c or C_LAB)],jost(size,"Medium"),track=9,shadow=9)
# --- zona superior, centrada ---
def top(lab,lines,t0,t1,size=58,y=282,lt=None,color=WHITE,sfx="whoosh",gap=None):
    """etiqueta + regla + título en la fuente de título. lines: [(texto, t_aparece o None, color o None)]"""
    tpan.append((t0,t1)); nocap.append((t0-0.25,t1+0.35)); yy=y
    if lab:
        els.append(El(label(lab),CX,yy,t0,t1,anchor="c",sfx=sfx)); els.append(El(rule(84),CX,yy+54,t0+0.05,t1,anchor="c",dy=0,din=0.5)); yy+=84; sfx=None
    f=abo(size); st=min(TRAZO,2 if size>=50 else 1); ct,cb=capm(f,st); gap=gap or int(size*1.18)
    for k,ln in enumerate(lines):
        s_,tl,cl=(ln+(None,None))[:3] if isinstance(ln,tuple) else (ln,None,None)
        els.append(El(text([(s_,cl or color)],f,track=max(2,size//18),stroke=st,shadow=8),CX,yy-ct,(tl if tl is not None else t0+0.12+0.12*k),t1,anchor="c",dy=18,din=0.45,sfx=(sfx if k==0 else ("tick" if tl is not None else None))))
        yy+=gap
    return yy
def titulo(main,apoyo,t0,t1,y=300,size=88,ta=None,tm=None,asize=60,sfx=None,maxw=930):
    """Dos jerarquías: principal en la fuente de título y color de acento (una o dos líneas), apoyo en la fuente de apoyo en claro."""
    tpan.append((t0,t1)); nocap.append((t0-0.25,t1+0.35)); yy=y
    main=[main] if isinstance(main,str) else (main or [])
    if main:
        while size>40 and max(ImageDraw.Draw(Image.new("L",(4,4))).textlength(m,font=abo(size))+max(2,size//18)*len(m) for m in main)>maxw: size-=2
        f=abo(size); ct,cb=capm(f,TRAZO)
        for k,m in enumerate(main):
            els.append(El(text([(m,GOLD)],f,track=max(2,size//18),stroke=TRAZO,shadow=9),CX,yy-ct,(tm if tm is not None else t0)+0.12*k,t1,anchor="c",dy=18,din=0.45,sfx=(sfx if k==0 else None))); yy+=(cb-ct)+26
        yy+=8
    if apoyo:
        fa=fra(asize)
        while asize>36 and ImageDraw.Draw(Image.new("L",(4,4))).textlength(apoyo,font=fa)>maxw: asize-=2; fa=fra(asize)
        at,ab=capm(fa); els.append(El(text([(apoyo,WHITE)],fa,shadow=9),CX,yy-at+6,(ta if ta is not None else t0+0.25),t1,anchor="c",dy=14,din=0.45)); yy+=(ab-at)+30
    return yy
def sub(y,t,t1,s_,color=None,size=33,sfx=None): els.append(El(label(s_,color or C_HI,size),CX,y,t,t1,anchor="c",dy=14,sfx=sfx))
# --- zona inferior, columna izquierda ---
def bhead(lab,y,t0,t1,sfx="whoosh"):
    bpan.append((t0,t1)); nocap.append((t0-0.2,t1+0.35)); els.append(El(label(lab),X,y,t0,t1,sfx=sfx,dy=0,dx=-16)); els.append(El(rule(84),X,y+56,t0+0.05,t1,wipe=True,din=0.5))
def _markcanvas(size,mark,color=None,w=900):
    f=jost(size,"Regular"); cy=14+xmid(f); im=Image.new("RGBA",(w,size+70),(0,0,0,0)); d=ImageDraw.Draw(im); g=(color or C_GFX)+(255,); x=14
    if mark=="dot": d.ellipse([x,cy-7,x+14,cy+7],fill=g)
    elif mark=="check": d.line([x,cy,x+8,cy+9,x+22,cy-11],fill=g,width=4,joint="curve")
    elif mark=="x": d.line([x+2,cy-11,x+24,cy+11],fill=g,width=4); d.line([x+24,cy-11,x+2,cy+11],fill=g,width=4)
    elif mark.startswith("i:"): ic=icon(mark[2:],46); im.alpha_composite(ic,(0,int(cy-23-14)))
    return im
def it(y,t,t1,runs,mark="dot",size=50,sfx="tick",tx=None,x=None):
    if isinstance(runs,str): runs=[(runs,0)]
    tx=tx or (38 if mark=="dot" else 70 if mark.startswith("i:") else 50); im=_markcanvas(size,mark); xx=14+tx; d=ImageDraw.Draw(im)
    for k,(s_,b_) in enumerate(runs):
        f=jost(size,"SemiBold" if b_ else "Regular"); ti=text([(s_,WHITE if b_!=2 else GRAY)],f,shadow=6)
        im.alpha_composite(ti,(int(round(xx-(ti.info["ink_l"] if k==0 else ti.info["pad"]))),14-ti.info["pad"])); xx+=d.textlength(s_,font=f)
    els.append(El(im,x or X,y,t,t1,dx=-18,dy=0,sfx=sfx))
def third(t0,t1,y=1150):
    nocap.append((t0-0.2,t1+0.35))
    """isotipo a la izquierda, bloque de texto a la derecha, misma altura"""
    f=abo(62); f2=jost(30,"Medium"); ct,cb=capm(f,TRAZO); c2t,c2b=capm(f2); hb=(cb-ct)+22+(c2b-c2t)
    iso=Image.open(os.path.join(BDIR,BR["isotipo"])).convert("RGBA"); iso=iso.resize((hb,hb),Image.LANCZOS); im=Image.new("RGBA",(hb+28,hb+28),(0,0,0,0)); im.paste(iso,(14,14),iso)
    bpan.append((t0,t1)); els.append(El(im,X,y,t0,t1,dy=0,dx=-16,sfx="whoosh")); tx=X+hb+26
    els.append(El(text([(BR["nombre"],WHITE)],f,track=5,stroke=TRAZO,shadow=7),tx,y-ct,t0+0.12,t1,wipe=True,din=0.5))
    els.append(El(text([(BR["rol"],GOLD)],f2,track=6,shadow=5),tx,y+(cb-ct)+22-c2t,t0+0.3,t1,dy=0,dx=-12))
exec(open(os.path.join(MOTOR,"mg.py"),encoding="utf-8").read())
build()
NOCAP=[(M(a),M(b)) for a,b in nocap]
tpan=[((-1 if a<=0 else M(a)),M(b)) for a,b in tpan]; bpan=[((-1 if a<=0 else M(a)),M(b)) for a,b in bpan]; caps=[(M(a),M(b),r) for a,b,r in caps]
# ---------- degradados ----------
gy=np.linspace(0,1,H)
def _grad(al): return Image.fromarray(np.dstack([np.full((H,W),9,np.uint8)]*3+[np.tile((np.clip(al,0,1)*255).astype(np.uint8)[:,None],(1,W))]),"RGBA")
def fade(im,a):
    if a>=0.999: return im
    o=im.copy(); o.putalpha(o.getchannel("A").point(lambda v:int(v*a))); return o
def _pa(pans,t):
    pa=0
    for p0,p1 in pans:
        if p0-0.01<=t<=p1+0.4: pa=max(pa, ease((t-p0)/0.35) if t<p1 else 1-ease((t-p1)/0.4))
    return pa
TOPN=Image.fromarray(np.dstack([np.zeros((H,W),np.uint8)]*3+[np.tile((np.clip(1-gy/0.40,0,1)**0.75*0.90*255).astype(np.uint8)[:,None],(1,W))]),"RGBA")
CAM=[(M(a_),M(b_),k_,z_) for a_,b_,k_,z_ in globals().get("CAM",[])]
def _camsnap(t):   # el close up entra y sale en un corte si hay uno a menos de 0.3 s: nunca un salto pegado a otro
    c=min([c_/FPS for c_ in OUTCUTS]+[0.0,len(KEEP)/FPS],key=lambda c_: abs(c_-t)); return c if abs(c-t)<0.3 else t
CAM=[(_camsnap(a_),_camsnap(b_),k_,z_) for a_,b_,k_,z_ in CAM]
def _snap(t):   # corte o inicio de frase mas cercano, en tiempo de salida
    return min([c/FPS for c in OUTCUTS]+[M(a_) for a_,_,_ in SEG]+[0.0,len(KEEP)/FPS],key=lambda c: abs(c-M(t)))
# momento en blanco y negro: una frase corta entera, de corte a corte, con close up y golpe grave
def _snapcut(t):   # corte real mas cercano (no inicio de frase): el regreso a color cae justo donde cambia la toma
    return min([c/FPS for c in OUTCUTS]+[len(KEEP)/FPS],key=lambda c: abs(c-M(t)))
BN=[(_snap(a_),_snapcut(b_)) for a_,b_ in globals().get("BN",[])][:1]   # solo 1 por video
BN_OUT=globals().get("BN_OUT",0)   # 0: vuelve a color con corte seco en el corte real
def en_bn(t): return any(a_-1e-6<=t<b_-1e-6 for a_,b_ in BN)
def bn(img,t):
    k=1.0 if en_bn(t) else max([1-((t-b_)*FPS+1)/(BN_OUT+1) for _,b_ in BN if 0<=t-b_<BN_OUT/FPS-1e-6]+[0.0])
    if k<=0: return img
    g=np.asarray(img.convert("L")).astype(np.float32); g=np.clip((g-128)*1.18+124,0,255).astype(np.uint8); g=Image.merge("RGB",[Image.fromarray(g)]*3)
    return g if k>=1 else Image.blend(img.convert("RGB"),g,k)
def bn_flash(c,t):
    for a_,b_ in BN:
        d=t-a_
        if -1e-6<=d<4/FPS-1e-6: c.alpha_composite(Image.new("RGBA",(W,H),(255,255,255,int(215*(1-round(d*FPS)/4)))))   # tolerancia: el destello cae en el primer fotograma del blanco y negro
# transicion de zoom con desenfoque: en los ultimos fotogramas antes de un corte la imagen se acerca y se desenfoca
ZT_N=int(globals().get("ZT_N",5))   # fotogramas de la transicion de zoom antes del corte (3 = mas rapida)
ZTC=sorted({int(round(_snap(t_)*FPS)) for t_ in globals().get("ZT",[])})
def ztrans(img,i):
    for c in ZTC:
        d=c-i
        if 1<=d<=ZT_N:
            p=((ZT_N+1-d)/ZT_N)**2; z=1+0.20*p; w_,h_=W/z,H/z; x0=(W-w_)/2; y0=(H-h_)*0.40
            return img.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+w_,y0+h_)).filter(ImageFilter.GaussianBlur(1.5+7*p))
    return img
def _smooth(p): p=min(1,max(0,p)); return p*p*(3-2*p)
TOP_A=globals().get("TOP_A",0.62); BOT_A=globals().get("BOT_A",0.55)   # fuerza de los degradados fijos; 0 los apaga
_GT=fade(_grad(np.clip(1-gy/0.40,0,1)**0.7*0.84),TOP_A) if TOP_A>0 else None
_GB=fade(_grad(np.clip((gy-globals().get("BP0",0.44))/0.16,0,1)**1.3*0.70),BOT_A) if BOT_A>0 else None
_GS=_grad(np.clip((gy-0.62)/0.38,0,1)**1.2*0.60)                          # base para subtitulos
def frame(img,t):
    c=bn(img,t).convert("RGBA")
    c.alpha_composite(_GS)
    if _GT is not None: c.alpha_composite(_GT)
    if _GB is not None: c.alpha_composite(_GB)
    for e in els: e.draw(c,t)
    for i,(a,b,_) in enumerate(caps):
        if a<=t<b and not any(n0<=a+0.12<=n1 for n0,n1 in NOCAP):
            ci=cap_img(i); p=ease((t-a)/0.1); c.alpha_composite(fade(ci,0.35+0.65*p),((W-ci.width)//2,CAPY-ci.info['pad']+int(8*(1-p)))); break
    bn_flash(c,t)
    return ztrans(c.convert("RGB"),int(round(t*FPS)))
def camz(t):
    if en_bn(t): return 1.12
    for a_,b_,k_,z_ in CAM:
        if a_<=t<b_: return z_ if k_=="punch" else 1+(z_-1)*_smooth((t-a_)/(b_-a_))
    return 1.0
XF=globals().get("XF",6)              # fotogramas de disolvencia en cortes; 0 = cortes secos
ENCUADRES=globals().get("ENCUADRES")  # zoom absoluto por tramo entre cortes (1.0 = cuadro completo), tope 1.32
_EC=[]
_ENCMIN=int(globals().get("ENC_MIN",12))   # fotogramas minimos entre dos cambios de encuadre (60 = 2 s)
for c in OUTCUTS:   # cortes que cambian de encuadre: se ignoran los que quedan muy cerca del anterior (evita saltos seguidos)
    if not _EC or c-_EC[-1]>=_ENCMIN: _EC.append(c)
def reframe(img,i):
    k=sum(1 for c in OUTCUTS if c<=i); zc=camz(i/FPS)
    if ENCUADRES:
        k=sum(1 for c in _EC if c<=i)
        z=min(1.32,ENCUADRES[k%len(ENCUADRES)]*zc); w,h=W/z,H/z; x0=(W-w)*0.5
        y0=(H-h)*min(globals().get("ENC_ANCLA",0.2),max(0.0,(z-1.08)/0.22*0.2))   # mas cerca, ancla un poco mas abajo; ENC_ANCLA=0 la deja arriba (persona lejos, cabeza alta)
        return img.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+w,y0+h))
    z=ZB*(1.035 if k%2 else 1.0)*zc; w,h=W/z,H/z; x0=(W-w)*0.5; f0=(0.0 if k%2==0 else 0.12); y0=(H-h)*(f0+(0.30-f0)*min(1,(zc-1)/0.10))
    return img.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+w,y0+h))
def read():
    p=subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield Image.frombuffer("RGB",(W,H),b,"raw","RGB",0,1)
def grab(j):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(j/FPS),"-i",SRC,"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE).stdout
    return Image.frombuffer("RGB",(W,H),b,"raw","RGB",0,1)
exec(open(os.path.join(MOTOR,"sfx.py"),encoding="utf-8").read())
# ---------- cierre: logo animado (CIERRE="logo", por defecto) o sin cierre (CIERRE=None) ----------
CIERRE=globals().get("CIERRE","logo")
if CIERRE:
    TAIL=int(4.0*FPS); plate=_logo_cierre.crear(BR,BDIR,text([(BR["usuario"].upper(),(170,170,170))],jost(28,"Medium"),track=8) if BR.get("usuario") else None,W,H,FPS)
else: TAIL=0
if __name__=="__main__":
    if sys.argv[1]=="test":
        for ts in sys.argv[2:]:
            t=M(float(ts)); i=min(len(KEEP)-1,int(round(t*FPS))); frame(reframe(grab(KEEP[i]),i),t).save(f"t_{ts}.jpg",quality=88)
    elif sys.argv[1]=="logo":
        ims=[plate(q) for q in (10,22,34,48,62,100)]; c=Image.new("RGB",(W//3*6,H//3))
        for k,im in enumerate(ims): c.paste(im.resize((W//3,H//3),Image.LANCZOS),(k*W//3,0))
        c.save("logo_seq.jpg",quality=88)
    else:
        v,sr=sf.read(VOICE); spf=sr//FPS; runs=[]; start=KEEP[0]; prev=KEEP[0]
        for j in KEEP[1:]+[None]:
            if j is None or j!=prev+1: runs.append((start,prev+1)); start=j
            prev=j
        xf=int(0.012*sr); acc=[]; tailprev=None
        for a_,b_ in runs:
            seg=v[a_*spf:min(len(v),b_*spf+xf)].copy()
            if tailprev is not None:
                r=np.linspace(0,1,xf)[:,None]; m_=min(xf,len(seg),len(tailprev)); seg[:m_]=tailprev[:m_]*(1-r[:m_])+seg[:m_]*r[:m_]
            body=seg[:(b_-a_)*spf]; tailprev=seg[(b_-a_)*spf:]; acc.append(body)
        v=np.vstack(acc); f_=int(0.08*sr); v[-f_:]*=np.linspace(1,0,f_)[:,None]; v=np.vstack([v,np.zeros((TAIL*spf,2))])
        SFX[:]=[x for x in SFX if x[1] in ("pop","hit","roll","thud")]+[(a_,"boom") for a_,_ in BN]   # sonido solo en momentos clave, nunca en transiciones
        print("sfx contenido",len(SFX)); T_PL=len(KEEP)/FPS
        if TAIL: SFX.append((T_PL+0.2,"whoosh")); SFX.append((T_PL+1.0,"shimmer"))
        fx=sfx_track(len(v)/sr,sr); n=min(len(v),len(fx)); sf.write("mezcla.wav",np.clip(v[:n]+fx[:n,None],-1,1),sr)
        out=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mezcla.wav","-map","0:v","-map","1:a","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        held=None; prev=None; i=0; cuts=set(OUTCUTS); last=None
        for j,im in enumerate(read()):
            if j>=NSRC: break
            if j in _removed: continue
            cur=reframe(im,i)
            if XF>0 and i in cuts and i not in ZTC and not any(a_*FPS-1<=i<=b_*FPS+1 for a_,b_ in BN): held=(prev,i)   # disolvencia solo en cortes sin otra transicion, nunca en el blanco y negro
            fading=held is not None and i-held[1]<XF
            if fading: cur=Image.blend(held[0],cur,(i-held[1]+1)/(XF+1))
            else: prev=cur
            last=frame(cur,i/FPS); out.stdin.write(last.tobytes()); i+=1
        for q in range(TAIL):
            pl=plate(q); out.stdin.write((Image.blend(last,pl,ease(q/10)) if q<10 else pl).tobytes())
        out.stdin.close(); out.wait(); print("frames",i+TAIL,"dur",round((i+TAIL)/FPS,2),"sfx",len(SFX),"cortes",len(OUTCUTS))
        VEL=float(globals().get("VEL",1.0))   # acelera la parte hablada sin cambiar el tono de voz; el logo final queda a velocidad normal
        if abs(VEL-1.0)>1e-3:
            tmp=sys.argv[1]+".lento.mp4"; os.replace(sys.argv[1],tmp); Tp=len(KEEP)/FPS
            fc=(f"[0:v]trim=0:{Tp},setpts=(PTS-STARTPTS)/{VEL},fps={FPS}[v0];[0:v]trim={Tp},setpts=PTS-STARTPTS[v1];"
                f"[0:a]atrim=0:{Tp},asetpts=PTS-STARTPTS,atempo={VEL}[a0];[0:a]atrim={Tp},asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
            if not TAIL: fc=f"[0:v]setpts=PTS/{VEL},fps={FPS}[v];[0:a]atempo={VEL}[a]"
            subprocess.run(["ffmpeg","-v","error","-y","-i",tmp,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",sys.argv[1]],check=True)
            os.remove(tmp); print("velocidad",VEL,"dur final",round(Tp/VEL+TAIL/FPS,2))
