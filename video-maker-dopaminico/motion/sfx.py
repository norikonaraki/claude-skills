def sfx_track(dur,sr=48000):
    rng=np.random.default_rng(7); out=np.zeros(int(dur*sr)+sr)
    def env_exp(n,tau): return np.exp(-np.arange(n)/(tau*sr))
    def whoosh():
        n=int(0.5*sr); x=rng.standard_normal(n); y=np.zeros(n); f=np.linspace(500,2600,n); b1=b2=0.0; q=0.9
        for i in range(n):
            w=2*np.sin(np.pi*f[i]/sr); b1+=w*b2; hp=x[i]-b1-q*b2; b2+=w*hp; y[i]=b2
        e=np.sin(np.linspace(0,np.pi,n))**2.2; return y/np.abs(y).max()*e*0.045
    def tick():
        n=int(0.09*sr); t=np.arange(n)/sr; y=(np.sin(2*np.pi*1650*t)+0.5*np.sin(2*np.pi*2480*t))*env_exp(n,0.014); return y*0.03
    def pop():
        n=int(0.16*sr); t=np.arange(n)/sr; f=620+520*(1-np.exp(-t/0.02)); y=np.sin(2*np.pi*np.cumsum(f)/sr)*env_exp(n,0.035); return y*0.05
    def hit():
        n=int(0.8*sr); t=np.arange(n)/sr; f=48+38*np.exp(-t/0.06); y=np.sin(2*np.pi*np.cumsum(f)/sr)*env_exp(n,0.2); a=min(n,int(0.004*sr)); y[:a]*=np.linspace(0,1,a); return y*0.16+np.r_[whoosh(),np.zeros(n-int(0.5*sr))]*0.5
    def shimmer():
        n=int(1.4*sr); t=np.arange(n)/sr; e=np.minimum(t/0.12,1)*np.exp(-t/0.45); y=sum(np.sin(2*np.pi*f*t+p)*g for f,p,g in [(1318.5,0,1),(1975.5,1,0.6),(2637,2,0.35),(3951,0.5,0.15)]); return y*e*0.018+np.r_[hit(),np.zeros(n-int(0.8*sr))]*0.6
    def roll(d=0.9):
        # conteo: un clic seco por cada salto de la cifra, al ritmo de la animacion (rapido al inicio, se frena al llegar). Mismo tono, sin efecto de juego
        y=np.zeros(int((d+0.1)*sr)); nk=int(d/0.055); m=int(0.012*sr); tt=np.arange(m)/sr
        for k in range(nk):
            t=d*(1-(1-k/nk)**(1/3)); w=(np.diff(rng.standard_normal(m+1))*np.exp(-tt/0.0015)*0.6+np.sin(2*np.pi*3100*tt)*np.exp(-tt/0.002)*0.4)*0.03*(0.85+0.3*rng.random())
            i=int(t*sr); y[i:i+m]+=w
        return y
    def thud():
        # golpe grave suave al llegar a la cifra final
        n=int(0.45*sr); t=np.arange(n)/sr; f=72-26*(1-np.exp(-t/0.05)); y=np.sin(2*np.pi*np.cumsum(f)/sr)*env_exp(n,0.11); a=int(0.003*sr); y[:a]*=np.linspace(0,1,a); return y*0.13
    def boom():
        # golpe grave y seco para el momento en blanco y negro
        n=int(1.1*sr); t=np.arange(n)/sr; f=42+70*np.exp(-t/0.045); y=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t/0.32); a=int(0.003*sr); y[:a]*=np.linspace(0,1,a)
        c=rng.standard_normal(int(0.03*sr))*np.exp(-np.arange(int(0.03*sr))/(0.006*sr)); y[:len(c)]+=c*0.25; return y*0.22*globals().get("BOOM_GAIN",1.0)   # BOOM_GAIN en conf.py para bajarlo
    lib={"whoosh":whoosh(),"tick":tick(),"pop":pop(),"hit":hit(),"shimmer":shimmer(),"roll":roll(),"thud":thud(),"boom":boom()}
    for t,name in SFX:
        w=lib[name]; i=int(max(0,t)*sr); out[i:i+len(w)]+=w[:len(out)-i]
    return out[:int(dur*sr)]
