"""Portada del video: un fotograma con dos líneas de texto arriba, en la fuente y el color de portada de la marca.
Uso: python3 portada.py <marca> <fotograma.png> "LÍNEA 1" "LÍNEA 2" <zoom> <centro_x> <salida.jpg> [desenfoque]
El desenfoque del fondo (por ejemplo 7) necesita rembg."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, sys
W,H=1080,1920; BUT=(255,247,176); F=""   # BUT y F se fijan desde la ficha de marca
def line(s,name,cap_h,sx,wght=None,track=0.0):
    f=ImageFont.truetype(F+name,300)
    if wght: f.set_variation_by_axes([wght])
    t=Image.new("L",(900,900),0); ImageDraw.Draw(t).text((200,200),"H",font=f,fill=255); bb=t.getbbox(); ch=bb[3]-bb[1]
    d=ImageDraw.Draw(Image.new("L",(4,4))); x=0; pos=[]
    for c in s: pos.append((c,x)); x+=d.textlength(c,font=f)+300*track
    im=Image.new("L",(int(x)+200,600),0); dd=ImageDraw.Draw(im)
    for c,px in pos: dd.text((100+px,100-(bb[1]-200)+120),c,font=f,fill=255)
    b=im.getbbox(); im=im.crop((b[0],120+100-140,b[2],120+100+ch+20))   # incluye tildes arriba
    k=cap_h/ch; im=im.resize((max(1,int(im.width*k*sx)),int(im.height*k)),Image.LANCZOS); im.info['top']=int(140*k); return im
def cover(bgfile,lines,name,sx,z,cx,dy=0,y0=300,cap=118,gap=62,wght=None,track=0.0,blurbg=0,dark=0.0,maxw=900):
    src=Image.open(bgfile).convert("RGB"); w,h=W/z,H/z; x0=min(max(0,cx-w/2),W-w); im=src.resize((W,H),Image.LANCZOS,box=(x0,0,x0+w,h))
    def shift(i):
        if not dy: return i
        o=Image.new(i.mode,(W,H)); o.paste(i.crop((0,0,W,dy)).transpose(Image.FLIP_TOP_BOTTOM),(0,0)); o.paste(i,(0,dy)); return o
    im=shift(im); c=im.convert("RGBA")
    if blurbg:
        from rembg import remove, new_session
        cut=remove(src,session=new_session("u2net_human_seg")); a=cut.getchannel("A").filter(ImageFilter.GaussianBlur(1.2)).point(lambda v:max(0,min(255,int((v-40)*1.25)))); cut.putalpha(a)
        cut=cut.resize((W,H),Image.LANCZOS,box=(x0,0,x0+w,h)); cut2=Image.new("RGBA",(W,H),(0,0,0,0)); cut2.paste(cut,(0,dy)); cut=cut2; c=ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(blurbg))).enhance(0.9).convert("RGBA"); c.alpha_composite(cut)
    if dark:
        g=np.linspace(0,1,H); al=np.clip(1-g/0.42,0,1)**0.8*dark; c.alpha_composite(Image.fromarray(np.dstack([np.full((H,W),10,np.uint8)]*3+[np.tile((al*255).astype(np.uint8)[:,None],(1,W))]),"RGBA"))
    y=y0
    for s in lines:
        m=line(s,name,cap,sx,wght,track).filter(ImageFilter.MaxFilter(3))
        if m.width>maxw: m=m.resize((maxw,m.height),Image.LANCZOS)
        L=Image.new("L",(W,H),0); L.paste(m,((W-m.width)//2,y-m.info['top']))
        sh=L.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.55)); c.alpha_composite(Image.merge("RGBA",[Image.new("L",(W,H),0)]*3+[sh]))
        gl=L.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*0.35)); c.alpha_composite(Image.merge("RGBA",[Image.new("L",(W,H),v) for v in BUT]+[gl]))
        c.alpha_composite(Image.merge("RGBA",[Image.new("L",(W,H),v) for v in BUT]+[L])); y+=cap+gap
    return c.convert("RGB")
if __name__=="__main__":
    import os
    marca,bg,l1,l2,z,cx,out=sys.argv[1:8]; KIT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(KIT,"comun"))
    import marca as _m; BR,BDIR=_m.cargar(marca); BR["portada_fuente"]=_m.ruta_fuente(BR["portada_fuente"],BDIR); BUT=tuple(BR["portada_color"])
    cover(bg,[l1,l2],name=BR["portada_fuente"],sx=BR.get("portada_estrechar",1.0),z=float(z),cx=float(cx),y0=292,cap=112,gap=56,blurbg=int(sys.argv[8]) if len(sys.argv)>8 else 0).save(out,quality=93)
