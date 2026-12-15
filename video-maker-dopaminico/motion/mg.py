# ---------- motion graphics de apoyo ----------
def icon(name,S,c=None):
    c=c or C_GFX
    B=S*4; im=Image.new("RGBA",(B,B),(0,0,0,0)); d=ImageDraw.Draw(im); w=max(4,int(B/13)); g=c+(255,)
    def L(*p,close=False):
        pts=[(x*B,y*B) for x,y in p]
        if close: pts.append(pts[0])
        d.line(pts,fill=g,width=w,joint="curve")
        for x,y in pts: d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=g)
    def C(x,y,r,fill=False): d.ellipse([(x-r)*B,(y-r)*B,(x+r)*B,(y+r)*B],outline=g,width=w,fill=g if fill else None)
    if name=="house": L((.1,.48),(.5,.12),(.9,.48)); L((.2,.42),(.2,.88),(.8,.88),(.8,.42)); L((.42,.88),(.42,.62),(.58,.62),(.58,.88))
    elif name=="doc": L((.22,.1),(.62,.1),(.8,.28),(.8,.9),(.22,.9),close=True); L((.62,.1),(.62,.28),(.8,.28)); [L((.36,y),(.66,y)) for y in (.5,.64,.78)]
    elif name=="columns": L((.1,.36),(.5,.1),(.9,.36),close=True); [L((x,.46),(x,.74)) for x in (.26,.5,.74)]; L((.1,.86),(.9,.86))
    elif name=="search": C(.4,.4,.27); L((.6,.6),(.88,.88))
    elif name=="tag": L((.1,.5),(.5,.1),(.9,.1),(.9,.5),(.5,.9),close=True); C(.7,.3,.06,True)
    elif name=="shield": L((.5,.08),(.84,.2),(.84,.55),(.72,.78),(.5,.92),(.28,.78),(.16,.55),(.16,.2),close=True); L((.36,.5),(.47,.62),(.66,.4))
    elif name=="percent": C(.28,.28,.13); C(.72,.72,.13); L((.78,.16),(.22,.84))
    elif name=="lock": d.rounded_rectangle([.2*B,.46*B,.8*B,.9*B],radius=int(.06*B),outline=g,width=w); d.arc([.32*B,.12*B,.68*B,.72*B],180,360,fill=g,width=w); C(.5,.68,.045,True)
    elif name=="pin": d.arc([.26*B,.08*B,.74*B,.56*B],150,390,fill=g,width=w); L((.29,.44),(.5,.9),(.71,.44)); C(.5,.32,.06,True)
    elif name=="list": [(C(.2,y,.045,True),L((.36,y),(.84,y))) for y in (.28,.5,.72)]
    elif name=="chat": d.rounded_rectangle([.1*B,.14*B,.9*B,.72*B],radius=int(.12*B),outline=g,width=w); L((.3,.72),(.26,.9),(.46,.72)); [C(x,.43,.04,True) for x in (.34,.5,.66)]
    elif name=="med": C(.5,.5,.4); L((.5,.3),(.5,.7)); L((.3,.5),(.7,.5))
    elif name=="down": L((.5,.12),(.5,.82)); L((.24,.56),(.5,.84),(.76,.56))
    elif name=="plus": L((.5,.2),(.5,.8)); L((.2,.5),(.8,.5))
    o=Image.new("RGBA",(S+28,S+28),(0,0,0,0)); sm=im.resize((S,S),Image.LANCZOS)
    sh=Image.new("RGBA",o.size,(0,0,0,0)); sh.paste((0,0,0,170),(14,16),sm.getchannel("A")); o=sh.filter(ImageFilter.GaussianBlur(5)); o.alpha_composite(sm,(14,14))
    o.info['pad']=14; o.info['ink_l']=14; o.info['tw']=S; return o
class Dyn:
    def __init__(s,fn,t0,t1,dout=0.3): s.fn=fn; s.t0=M(t0); s.t1=M(t1); s.dout=dout
    def draw(s,canvas,t):
        if t<s.t0 or t>s.t1+s.dout: return
        a=1 if t<=s.t1 else 1-ease((t-s.t1)/s.dout)
        L=Image.new("RGBA",(W,H),(0,0,0,0)); s.fn(L,ImageDraw.Draw(L),t-s.t0)
        if a<0.999: L.putalpha(L.getchannel("A").point(lambda v:int(v*a)))
        canvas.alpha_composite(L)
def fx(t,name): SFX.append((M(t),name))
def tput(L,im,x,y,a=1.0,anchor="l"):
    if a<=0.01: return
    if a<0.999: im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*a)))
    L.alpha_composite(im,(int(x-im.info['pad']-(im.info['tw']/2 if anchor=="c" else 0)),int(y-im.info['pad'])))
def glab(s_,c=GRAY,size=26): return text([(s_,c)],jost(size,"Medium"),track=6,shadow=5)
def grid100(t0,t1,tg1,tg2,y0=1040,etiqueta="DE CADA 100",n1=2,n2=3):
    """cuadrícula de 100: en tg1 se encienden n1 cuadros y en tg2 otros n2"""
    bpan.append((t0,t1)); S=30; G=12; x0=CX-(10*S+9*G)//2; lab=glab(etiqueta)
    a1=M(tg1)-M(t0); a2=M(tg2)-M(t0); fx(tg1,"pop"); fx(tg2,"pop"); fx(t0,"whoosh")
    def fn(L,d,tl):
        for k in range(100):
            r,c=divmod(k,10); p=ease((tl-0.1-0.018*(r+c))/0.3)
            if p<=0: continue
            x=x0+c*(S+G); y=y0+r*(S+G)+int(10*(1-p)); col=(255,255,255,int(70*p)); z=0
            for n,(ta,rng) in enumerate(((a1,range(0,n1)),(a2,range(n1,n1+n2)))):
                if k in rng and tl>=ta+0.07*(k-rng[0]):
                    q=ease((tl-ta-0.07*(k-rng[0]))/0.35); col=C_GFX+(255,); z=int(9*(1-q))
            d.rounded_rectangle([x-z,y-z,x+S+z,y+S+z],radius=6,fill=col)
        tput(L,lab,CX,y0+10*(S+G)+16,ease((tl-0.6)/0.4),"c")
    els.append(Dyn(fn,t0,t1))
def countup(t0,t1,y,v,size=72,pre="",dur=0.9,suf="",step=100):
    """cifra que sube hasta v con clics y golpe grave al llegar. pre y suf: texto antes y después (pre="$")"""
    f=abo(size); ct,cb=capm(f,TRAZO); mk=lambda n: text([(pre+f"{n:,}"+suf,C_GFX)],f,track=4,stroke=TRAZO,shadow=8); fin=mk(v); x=CX-fin.info['tw']/2+ (fin.info['ink_l']-fin.info['pad'])*0
    fx(t0,"roll"); fx(t0+dur,"thud")   # clics secos mientras sube la cifra y golpe grave suave al llegar
    def fn(L,d,tl):
        p=ease(tl/dur); im=fin if p>=0.999 else mk(int(v*p/step)*step); tput(L,im,x,y-ct,min(1,tl/0.15))
    els.append(Dyn(fn,t0,t1))
def obox(s_,w=560,h=88):
    im=Image.new("RGBA",(w+28,h+28),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([14,14,14+w,14+h],radius=12,outline=C_GFX+(255,),width=3,fill=(10,10,10,120))
    f=jost(34,"Medium"); ti=text([(s_,WHITE)],f,track=5); ct,cb=capm(f); im.alpha_composite(ti,(int(14+w/2-ti.info['pad']-ti.info['tw']/2),int(14+h/2-(ct+cb)/2-ti.info['pad']))); im.info['pad']=14; im.info['ink_l']=14; im.info['tw']=w; return im
def fillbar(t0,t1,ta,tstop,y=1190,w=760,h=30,frac=0.7,l1="LO QUE TIENES",l2="LO QUE CUBRE",l3="LO QUE FALTA"):
    """barra que se llena hasta frac y marca lo que falta"""
    bpan.append((t0,t1)); x0=CX-w//2; a_=M(ta)-M(t0); b_=M(tstop)-M(t0); l1=glab(l1); l2=glab(l2,C_GFX); l3=glab(l3,WHITE); fx(ta,"whoosh"); fx(tstop,"pop")
    def fn(L,d,tl):
        p0=ease(tl/0.4); p=ease((tl-a_)/max(0.3,b_-a_)); q=ease((tl-b_-0.1)/0.5)
        d.rounded_rectangle([x0,y,x0+w,y+h],radius=h//2,outline=(255,255,255,int(150*p0)),width=2)
        if p>0: d.rounded_rectangle([x0,y,x0+max(h,int(w*frac*p)),y+h],radius=h//2,fill=C_GFX+(255,))
        tput(L,l1,x0+2,y-52,p0)
        if p>=0.98: d.line([x0+w*frac,y-14,x0+w*frac,y+h+14],fill=WHITE+(255,),width=3); tput(L,l2,x0+w*frac/2,y+h+26,1,"c")
        if q>0:
            for xx in range(int(x0+w*frac+14),x0+w-10,22): d.line([xx,y+h/2,xx+10,y+h/2],fill=(255,255,255,int(255*q)),width=4)
            tput(L,l3,x0+w*(1+frac)/2,y+h+26,q,"c")
    els.append(Dyn(fn,t0,t1))
def savebars(t0,t1,tc,base=1400,etiqueta="MES",n=6):
    """aportes periódicos: n barras iguales y en tc cada una recibe su aporte"""
    bpan.append((t0,t1)); bw=88; g=42; x0=CX-(n*bw+(n-1)*g)//2; c_=M(tc)-M(t0); labs=[glab(f"{etiqueta} {i+1}",GRAY,24) for i in range(n)]; fx(t0,"whoosh"); fx(tc,"tick"); fx(tc+0.3,"tick"); fx(tc+0.6,"pop")
    def fn(L,d,tl):
        for i in range(n):
            p=ease((tl-0.15-0.09*i)/0.5); 
            if p<=0: continue
            x=x0+i*(bw+g); hh=int(170*p); d.rounded_rectangle([x,base-hh,x+bw,base],radius=8,fill=(255,255,255,60),outline=(255,255,255,210),width=2)
            q=ease((tl-c_-0.1*i)/0.4)
            if q>0: d.rounded_rectangle([x,base-hh-46-int(26*(1-q)),x+bw,base-hh-8-int(26*(1-q))],radius=8,fill=C_GFX+(int(255*q),))
            tput(L,labs[i],x+bw/2,base+18,p,"c")
    els.append(Dyn(fn,t0,t1))
def cashbars(t0,t1,td,base=1380,l1="ANTES",l2="DESPUÉS",k=0.5):
    bpan.append((t0,t1)); bw=170; xa=CX-bw-60; xb=CX+60; d_=M(td)-M(t0); la=glab(l1); lb=glab(l2,C_GFX); fx(t0,"whoosh"); fx(td,"whoosh"); fx(td+0.7,"pop")
    def fn(L,d,tl):
        p=ease((tl-0.1)/0.5); q=ease((tl-d_)/0.8); ha=int(280*p); hb=int(280*p*(1-k*q))
        if p<=0: return
        d.rounded_rectangle([xa,base-ha,xa+bw,base],radius=10,fill=(255,255,255,60),outline=(255,255,255,210),width=2)
        d.rounded_rectangle([xb,base-hb,xb+bw,base],radius=10,fill=C_GFX+(255,))
        if q>0:
            ax=xb+bw+46; yy0=base-270; yy1=base-270+int(120*q)+30; c=(255,255,255,int(255*q)); d.line([ax,yy0,ax,yy1],fill=c,width=4); d.line([ax-16,yy1-18,ax,yy1,ax+16,yy1-18],fill=c,width=4,joint="curve")
        tput(L,la,xa+bw/2,base+20,p,"c"); tput(L,lb,xb+bw/2,base+20,p,"c")
    els.append(Dyn(fn,t0,t1))
def pulse(t0,t1,cx,cy,r0=96):
    def fn(L,d,tl):
        for ph in (0,0.6):
            u=((tl+ph)%1.2)/1.2; r=r0+70*u; d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=C_GFX+(int(190*(1-u)),),width=3)
        d.ellipse([cx-r0,cy-r0,cx+r0,cy+r0],outline=C_GFX+(255,),width=3,fill=(10,10,10,130))
    els.append(Dyn(fn,t0,t1))

def fullbar(t0,t1,dur=0.9,y=1180,w=760,h=30,l1="TOTAL",l2="CUBIERTO"):
    bpan.append((t0,t1)); x0=CX-w//2; a1=glab(l1); a2=glab(l2,C_GFX)
    def fn(L,d,tl):
        p0=ease(tl/0.4); p=ease((tl-0.1)/dur)
        d.rounded_rectangle([x0,y,x0+w,y+h],radius=h//2,outline=(255,255,255,int(150*p0)),width=2)
        if p>0: d.rounded_rectangle([x0,y,x0+max(h,int(w*p)),y+h],radius=h//2,fill=C_GFX+(255,))
        tput(L,a1,x0+2,y-52,p0); tput(L,a2,x0+w-a2.info['tw']-2,y+h+24,ease((tl-dur)/0.3))
    els.append(Dyn(fn,t0,t1))
def bounce(t0,t1,cx,cy,S=110):
    ic=icon("down",S)
    def fn(L,d,tl):
        a=ease(tl/0.3); off=int(16*abs(np.sin(tl*np.pi/0.9))); r=96
        d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=C_GFX+(int(255*a),),width=3,fill=(10,10,10,int(130*a))); tput(L,ic,cx-S/2,cy-S/2+off-6,a)
    els.append(Dyn(fn,t0,t1))
def weeks(t0,t1,y0=1150,dur=1.5,rows=3):
    bpan.append((t0,t1)); S=46; G=14; x0=CX-(7*S+6*G)//2; fx(t0,"whoosh"); [fx(t0+0.2+dur*k/3,"tick") for k in (1,2)]; fx(t0+0.2+dur,"pop")
    def fn(L,d,tl):
        a=ease(tl/0.3); n=7*rows*min(1,max(0,(tl-0.2)/dur))
        for k in range(7*rows):
            r,c=divmod(k,7); x=x0+c*(S+G); y=y0+r*(S+G); on=k<n
            d.rounded_rectangle([x,y,x+S,y+S],radius=8,fill=(C_GFX+(255,)) if on else (255,255,255,int(60*a)))
    els.append(Dyn(fn,t0,t1))
def duo(t0,t1,tl_,tr1,tr2,tmsg=None,y=1150,izq="TÚ",der="YO",pie="LO TUYO",filas=("Tarea 1","Tarea 2"),mensaje="Informado en cada paso"):
    """dos tarjetas: izquierda con una línea de pulso que se dibuja, derecha con dos filas que se van marcando. tmsg añade un globo de mensaje"""
    bpan.append((t0,t1)); cw=424; ch=280; xl=X; xr=W-X-cw; fT=abo(46); hT=text([(izq,C_GFX)],fT,track=4,stroke=min(TRAZO,1)); hY=text([(der,C_GFX)],fT,track=4,stroke=min(TRAZO,1))
    lp=glab(pie,WHITE,26); f=jost(38,"Regular"); r1=text([(filas[0],WHITE)],f); r2=text([(filas[1],WHITE)],f); msg=text([(mensaje,WHITE)],jost(36,"Medium")); ic=icon("chat",52)
    a_l=M(tl_)-M(t0); a1=M(tr1)-M(t0); a2=M(tr2)-M(t0); am=(M(tmsg)-M(t0)) if tmsg is not None else 1e9; fx(tr1,"pop"); fx(tr2,"pop")
    if tmsg is not None: fx(tmsg,"pop")   # sin tmsg no hay globo de mensaje
    pat=[(0,0),(.18,0),(.24,-.18),(.30,0),(.40,0),(.45,.25),(.50,-1),(.56,.6),(.61,0),(.74,0),(.80,-.25),(.87,0),(1,0)]
    def card(d,x,p):
        if p>0: d.rounded_rectangle([x,y+int(20*(1-p)),x+cw,y+ch+int(20*(1-p))],radius=22,outline=C_GFX+(int(255*p),),width=3,fill=(10,10,10,int(150*p)))
    def fn(L,d,tl):
        p=ease(tl/0.4); q=ease((tl-0.15)/0.4); card(d,xl,p); card(d,xr,q)
        tput(L,hT,xl+34,y+30,p); tput(L,hY,xr+34,y+30,q)
        if tl>a_l:
            u=((tl-a_l)%1.6)/1.3; x0_=xl+40; ww=cw-80; cy=y+170; pts=[]
            for px,py in pat:
                if px<=u: pts.append((x0_+ww*px,cy+py*62))
                else:
                    (ax,ay)=pat[pat.index((px,py))-1]; k=(u-ax)/(px-ax) if px>ax else 0
                    if 0<k<1: pts.append((x0_+ww*(ax+(px-ax)*k),cy+(ay+(py-ay)*k)*62))
                    break
            if len(pts)>1: d.line(pts,fill=WHITE+(255,),width=5,joint="curve"); hx,hy=pts[-1]; d.ellipse([hx-9,hy-9,hx+9,hy+9],fill=C_GFX+(255,))
            tput(L,lp,xl+cw/2,y+ch-56,ease((tl-a_l)/0.4),"c")
        for k,(im,ta) in enumerate(((r1,a1),(r2,a2))):
            yy=y+112+k*74; e=ease((tl-0.4-0.1*k)/0.4)
            if e<=0: continue
            d.rounded_rectangle([xr+40,yy,xr+82,yy+42],radius=8,outline=C_GFX+(int(255*e),),width=3); tput(L,im,xr+106,yy-6,e)
            c_=ease((tl-ta)/0.3)
            if c_>0: d.rounded_rectangle([xr+40,yy,xr+82,yy+42],radius=8,fill=C_GFX+(int(255*c_),)); d.line([xr+49,yy+22,xr+58,yy+31,xr+74,yy+11],fill=(15,15,15,int(255*c_)),width=5,joint="curve")
        m=ease((tl-am)/0.45)
        if m>0:
            wv=msg.info['tw']+150; mx=CX-wv/2; my=y+ch+44+int(26*(1-m)); d.rounded_rectangle([mx,my,mx+wv,my+84],radius=42,fill=(245,245,245,int(240*m)))
            mm=text([(mensaje,(20,20,20))],jost(36,"Medium")); tput(L,icon("chat",50,(20,20,20)),mx+26,my+16,m); tput(L,mm,mx+96,my+16,m)
            d.ellipse([mx+wv-22,my-10,mx+wv+10,my+22],fill=C_GFX+(int(255*m),))
    els.append(Dyn(fn,t0,t1))

def cards2(t0,t1,A,B,y=1130,fmt=None,step=1000):
    fmt=fmt or (lambda n: f"${n:,}")
    """dos tarjetas con cifra que sube. A,B=(titulo, valor, pie, t_inicio)"""
    bpan.append((t0,t1)); cw=424; ch=300; f=abo(64); ct,cb=capm(f,TRAZO)
    def fn(L,d,tl):
        for k,(ti,v,pie,ts) in enumerate((A,B)):
            x=X if k==0 else W-X-cw; a=M(ts)-M(t0); p=ease((tl-a)/0.4)
            if p<=0: continue
            oy=int(20*(1-p)); d.rounded_rectangle([x,y+oy,x+cw,y+ch+oy],radius=22,outline=C_GFX+(int(255*p),),width=3,fill=(10,10,10,int(150*p)))
            tput(L,glab(ti,WHITE,28),x+cw/2,y+34+oy,p,"c"); q=ease((tl-a-0.15)/0.8); n=int(v*q/step)*step
            tput(L,text([(fmt(n),C_GFX)],f,track=2,stroke=TRAZO),x+cw/2,y+118-ct+oy,p,"c"); tput(L,glab(pie,GRAY,26),x+cw/2,y+ch-64+oy,p,"c")
    els.append(Dyn(fn,t0,t1)); [(fx(ts+0.15,"roll"),fx(ts+0.95,"thud")) for ts in (A[3],B[3])]
def statement(t0,t1,y=1100,rows=5,dur=2.6,titulo="ESTADO DE CUENTA"):
    """estado de cuenta: filas que entran y se marcan"""
    bpan.append((t0,t1)); cw=640; x=CX-cw//2; rh=62; ch=96+rows*rh; hd=glab(titulo,WHITE,28); rng=np.random.default_rng(3); ws=[int(rng.integers(200,360)) for _ in range(rows)]
    def fn(L,d,tl):
        p=ease(tl/0.4); oy=int(20*(1-p)); d.rounded_rectangle([x,y+oy,x+cw,y+ch+oy],radius=22,outline=C_GFX+(int(255*p),),width=3,fill=(10,10,10,int(160*p))); tput(L,hd,x+36,y+30+oy,p)
        for k in range(rows):
            ta=0.4+dur*k/rows; e=ease((tl-ta)/0.3)
            if e<=0: continue
            yy=y+96+k*rh; d.rounded_rectangle([x+36,yy+8,x+36+int(ws[k]*e),yy+26],radius=9,fill=(255,255,255,int(150*e))); d.rounded_rectangle([x+cw-230,yy+8,x+cw-230+int(110*e),yy+26],radius=9,fill=C_GFX+(int(255*e),))
            c_=ease((tl-ta-0.25)/0.25)
            if c_>0: d.ellipse([x+cw-78,yy-4,x+cw-38,yy+36],fill=C_GFX+(int(255*c_),)); d.line([x+cw-68,yy+17,x+cw-60,yy+25,x+cw-47,yy+8],fill=(15,15,15,int(255*c_)),width=5,joint="curve")
    els.append(Dyn(fn,t0,t1)); fx(t0+0.4+dur,"pop")

def clones(t0,t1,tlab,y=1120,n=4,etiqueta="TODOS DICEN CASI LO MISMO"):
    bpan.append((t0,t1)); nocap.append((t0-0.1,t1+0.35)); tw=196; th=220; g=26; x0=CX-(n*tw+(n-1)*g)//2; lab=glab(etiqueta,WHITE,30); a=M(tlab)-M(t0); fx(tlab,"pop")
    def fn(L,d,tl):
        for k in range(n):
            p=ease((tl-0.3*k)/0.4)
            if p<=0: continue
            x=x0+k*(tw+g); oy=int(18*(1-p)); c=C_GFX+(int(255*p),); w_=(255,255,255,int(170*p))
            d.rounded_rectangle([x,y+oy,x+tw,y+th+oy],radius=18,outline=c,width=3,fill=(10,10,10,int(140*p)))
            d.ellipse([x+tw/2-30,y+26+oy,x+tw/2+30,y+86+oy],outline=c,width=3)
            for j,ww in enumerate((120,150,96)): d.rounded_rectangle([x+tw/2-ww/2,y+112+j*30+oy,x+tw/2+ww/2,y+126+j*30+oy],radius=7,fill=w_)
        tput(L,lab,CX,y+th+34,ease((tl-a)/0.4),"c")
    els.append(Dyn(fn,t0,t1))
def timeline(t0,t1,nodes,y=1230,xa=150,xb=None):
    """nodes=[(arriba, abajo, t)]"""
    bpan.append((t0,t1)); nocap.append((t0-0.1,t1+0.35)); xb=xb or W-xa; n=len(nodes); xs=[xa+(xb-xa)*k/(n-1) for k in range(n)]; f=abo(50)
    ims=[(text([(a_,C_GFX)],f,track=3,stroke=TRAZO,shadow=6),glab(b_,WHITE,26)) for a_,b_,_ in nodes]; ts=[M(t)-M(t0) for *_,t in nodes]; [fx(t,"pop") for *_,t in nodes]
    def fn(L,d,tl):
        p0=ease(tl/0.4); d.line([xa,y,xb,y],fill=(255,255,255,int(90*p0)),width=4); reach=xa
        for k in range(n):
            e=ease((tl-ts[k])/0.5)
            if e>0: reach=(xs[k-1] if k else xa)+(xs[k]-(xs[k-1] if k else xa))*e
        d.line([xa,y,reach,y],fill=C_GFX+(255,),width=6)
        for k in range(n):
            e=ease((tl-ts[k]-0.2)/0.4); r=16
            d.ellipse([xs[k]-r,y-r,xs[k]+r,y+r],fill=(C_GFX+(255,)) if e>0 else (60,60,60,int(255*p0)),outline=WHITE+(int(255*p0),),width=3)
            if e>0: tput(L,ims[k][0],xs[k],y-112-int(12*(1-e)),e,"c"); tput(L,ims[k][1],xs[k],y+40,e,"c")
    els.append(Dyn(fn,t0,t1))
def pingpong(t0,t1,ta,tb,tc,y=1150,tstop=None,dout=0.3,izq="UNO",der="OTRO",bola="TÚ"):
    """dos cajas y una bola que va y viene entre ellas (falta de coordinación). tstop: la bola deja de moverse y se queda quieta en el medio"""
    bpan.append((t0,t1)); nocap.append((t0-0.1,t1+0.35)); bw=300; bh=120; xl=X; xr=W-X-bw; A=obox(izq,bw,bh); B=obox(der,bw,bh); tu=text([(bola,(15,15,15))],jost(34,"SemiBold"),track=2)
    a_=M(ta)-M(t0); b_=M(tb)-M(t0); c_=M(tc)-M(t0); s_=(M(tstop)-M(t0)) if tstop is not None else 1e9; fx(ta,"pop"); fx(tb,"pop")
    def fn(L,d,tl):
        tput(L,A,xl,y,ease((tl-a_)/0.4)); tput(L,B,xr,y,ease((tl-b_)/0.4)); q=ease((tl-b_-0.2)/0.4)
        for xx in range(int(xl+bw+16),int(xr-16),26): d.line([xx,y+bh/2,xx+12,y+bh/2],fill=(255,255,255,int(150*q)),width=4)
        e=ease((tl-c_)/0.4)
        if e>0:
            uf=lambda q: 0.5+0.5*np.sin((q-c_)*2*np.pi/1.7-np.pi/2); u=uf(tl)
            if tstop is not None and tl>s_: k_=ease((tl-s_)/0.5); u=uf(s_)*(1-k_)+0.5*k_
            cx=xl+bw+70+(xr-xl-bw-140)*u; cy=y+bh+110; r=48
            d.line([cx,cy-r,cx,y+bh/2+6],fill=(255,255,255,int(120*e)),width=3); d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(245,245,245,int(255*e))); tput(L,tu,cx,cy-22,e,"c")
    els.append(Dyn(fn,t0,t1,dout=dout))
def missed(t0,t1,y=1110,rows=3,head="LLAMADAS",row="Llamada sin respuesta"):
    bpan.append((t0,t1)); nocap.append((t0-0.1,t1+0.35)); cw=640; x=CX-cw//2; rh=78; ch=96+rows*rh; hd=glab(head,WHITE,28); rt=text([(row,WHITE)],jost(38,"Regular")); [fx(t0+0.5+0.7*k,"pop") for k in range(rows)]
    def fn(L,d,tl):
        p=ease(tl/0.4); oy=int(20*(1-p)); d.rounded_rectangle([x,y+oy,x+cw,y+ch+oy],radius=22,outline=C_GFX+(int(255*p),),width=3,fill=(10,10,10,int(160*p))); tput(L,hd,x+36,y+30+oy,p)
        for k in range(rows):
            e=ease((tl-0.5-0.7*k)/0.35)
            if e<=0: continue
            yy=y+96+k*rh; cx_=x+62; d.ellipse([cx_-24,yy-2,cx_+24,yy+46],outline=C_GFX+(int(255*e),),width=3); d.line([cx_-10,yy+12,cx_+10,yy+32],fill=C_GFX+(int(255*e),),width=4); d.line([cx_+10,yy+12,cx_-10,yy+32],fill=C_GFX+(int(255*e),),width=4)
            tput(L,rt,x+110+int(14*(1-e)),yy-4,e)
    els.append(Dyn(fn,t0,t1))
def steps(t0,t1,n=5,dur=3.0,y=1200):
    bpan.append((t0,t1)); xa=170; xb=W-170; xs=[xa+(xb-xa)*k/(n-1) for k in range(n)]; f=jost(34,"SemiBold"); [fx(t0+0.3+dur*k/(n-1),"pop") for k in range(n)]
    def fn(L,d,tl):
        p0=ease(tl/0.4); u=min(1,max(0,(tl-0.3)/dur)); d.line([xa,y,xb,y],fill=(255,255,255,int(90*p0)),width=4); d.line([xa,y,xa+(xb-xa)*u,y],fill=C_GFX+(255,),width=6)
        for k in range(n):
            on=u>=k/(n-1)-1e-6; r=34; d.ellipse([xs[k]-r,y-r,xs[k]+r,y+r],fill=(C_GFX+(255,)) if on else (30,30,30,int(230*p0)),outline=(C_GFX if on else WHITE)+(int(255*p0),),width=3)
            tput(L,text([(str(k+1),(15,15,15) if on else WHITE)],f),xs[k],y-23,p0,"c")
    els.append(Dyn(fn,t0,t1))

def fondo(t0,t1,x0,y0,x1,y1,a=185):
    """tarjeta oscura suave detras de un grafico centrado, para que se lea sin degradado"""
    im=Image.new("RGBA",(x1-x0+28,y1-y0+28),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([14,14,14+x1-x0,14+y1-y0],radius=26,fill=(8,8,8,a)); im.info.update(pad=14,ink_l=14,tw=x1-x0)
    els.append(El(im,x0,y0,t0,t1,dy=0,din=0.35))

def foto(path,t0,t1,modo="tarjeta",y=1060,alto=520,sfx=None):
    """Imagen de apoyo real. modo "tarjeta": recuadro redondeado sobre el torso. modo "completa": casi toda la pantalla.
    Lleva un acercamiento lento para que no quede estatica. No poner titulos ni listas en el mismo tramo."""
    im0=Image.open(path).convert("RGB"); nocap_=False
    if modo=="completa": bx=(70,300,W-70,1500)
    else: bx=(CX-400,y,CX+400,y+alto); bpan.append((t0,t1))
    bw,bh=bx[2]-bx[0],bx[3]-bx[1]; r=bw/bh; iw,ih=im0.size
    if iw/ih>r: nw=int(ih*r); im0=im0.crop(((iw-nw)//2,0,(iw-nw)//2+nw,ih))
    else: nh=int(iw/r); im0=im0.crop((0,(ih-nh)//2,iw,(ih-nh)//2+nh))
    mk=Image.new("L",(bw,bh),0); ImageDraw.Draw(mk).rounded_rectangle([0,0,bw-1,bh-1],radius=28,fill=255)
    if sfx: fx(t0,sfx)
    D=M(t1)-M(t0)
    def fn(L,d,tl):
        p=ease(tl/0.35); z=1.0+0.06*min(1,tl/max(0.1,D)); w_,h_=im0.size; cw,ch=w_/z,h_/z
        fr_=im0.resize((bw,bh),Image.BILINEAR,box=((w_-cw)/2,(h_-ch)/2,(w_+cw)/2,(h_+ch)/2)); oy=int(24*(1-p))
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([bx[0],bx[1]+10+oy,bx[2],bx[3]+10+oy],radius=28,fill=(0,0,0,int(130*p))); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        L.paste(fr_,(bx[0],bx[1]+oy),mk.point(lambda v:int(v*p)))
    els.append(Dyn(fn,t0,t1))

def phone(t0,t1,y=1180,n=3,head="LLAMADAS",row="Llamada perdida",gap=0.6):
    """telefono con llamadas perdidas: entran una a una y el contador de la esquina sube"""
    bpan.append((t0,t1)); nocap.append((t0-0.1,t1+0.35)); pw=380; rh=88; ph=150+n*rh; x=CX-pw//2
    hd=glab(head,WHITE,26); rt=text([(row,WHITE)],jost(36,"Regular")); fb=jost(34,"SemiBold"); [fx(t0+0.5+gap*k,"pop") for k in range(n)]
    def _hs(S=46):   # auricular de telefono inclinado
        B=S*6; im=Image.new("RGBA",(B,B),(0,0,0,0)); dd=ImageDraw.Draw(im); c=C_GFX+(255,); R=B*0.62; cx_=B*0.95; cy_=B*0.5; w=int(B*0.16)
        dd.arc([cx_-R,cy_-R,cx_+R,cy_+R],start=145,end=215,fill=c,width=w)
        for ang in (145,215):
            q=np.radians(ang); px=cx_+(R-w/2)*np.cos(q); py=cy_+(R-w/2)*np.sin(q); dd.rounded_rectangle([px-B*0.06,py-B*0.10,px+B*0.25,py+B*0.10],radius=int(B*0.08),fill=c)
        im=im.rotate(-30,resample=Image.BICUBIC); im=im.crop(im.getbbox()); k=S/max(im.size); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        o=Image.new("RGBA",(im.width+28,im.height+28),(0,0,0,0)); o.alpha_composite(im,(14,14)); o.info['pad']=14; o.info['tw']=im.width; return o
    HS=_hs()
    def handset(L,cx,cy,a): tput(L,HS,cx-HS.info['tw']/2,cy-HS.height/2+14,a/255)
    def fn(L,d,tl):
        p=ease(tl/0.4); oy=int(20*(1-p)); a=int(255*p)
        d.rounded_rectangle([x,y+oy,x+pw,y+ph+oy],radius=48,outline=C_GFX+(a,),width=4,fill=(10,10,10,int(175*p)))
        d.rounded_rectangle([CX-46,y+18+oy,CX+46,y+30+oy],radius=6,fill=C_GFX+(a,))
        tput(L,hd,CX,y+62+oy,p,"c"); d.line([x+30,y+108+oy,x+pw-30,y+108+oy],fill=(255,255,255,int(60*p)),width=2)
        cnt=0
        for k in range(n):
            e=ease((tl-0.5-gap*k)/0.35)
            if e<=0: continue
            cnt+=1; yy=y+132+k*rh+oy; handset(L,x+62,yy+20,int(255*e)); tput(L,rt,x+112+int(14*(1-e)),yy,e)
        if cnt:
            bx,by=x+pw-14,y+14+oy; r=32; d.ellipse([bx-r,by-r,bx+r,by+r],fill=C_GFX+(a,))
            nb=text([(str(cnt),(15,15,15))],fb); tput(L,nb,bx,by-nb.info['pad']-14,p,"c")
    els.append(Dyn(fn,t0,t1))
