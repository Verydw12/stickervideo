# Efek suara disintesis dari kode: python3 sumber/sfx.py sfx
import numpy as np, wave, os, sys
R=44100; OUT=sys.argv[1]; rng=np.random.default_rng(7)
def t(d): return np.arange(int(R*d))/R
def env(n,a=.003,tau=.05):
    x=np.arange(n)/R; return np.minimum(x/a,1)*np.exp(-x/tau)
def tone(f0,d,f1=None,tau=.05,a=.003,h=0):
    x=t(d); f1=f0 if f1 is None else f1
    f=f0*(f1/f0)**(x/d); p=2*np.pi*np.cumsum(f)/R
    return (np.sin(p)+h*np.sin(2*p))*env(len(x),a,tau)
def band(n,lo,hi):
    S=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/R)
    lo=np.broadcast_to(lo,f.shape); S*= (f>lo)&(f<hi); y=np.fft.irfft(S,n); return y/np.abs(y).max()
def noise(d,lo,hi,tau,a=.001): n=int(R*d); return band(n,lo,hi)*env(n,a,tau)
def sweep(d,f0,f1,width=.6,peak=.55):
    n=int(R*d); hop=256; w=1024; src=rng.standard_normal(n+w); y=np.zeros(n+w); win=np.hanning(w); fr=np.fft.rfftfreq(w,1/R)
    for i in range(0,n,hop):
        u=i/n; fc=f0*(f1/f0)**u
        S=np.fft.rfft(src[i:i+w]*win)*np.exp(-((np.log(fr+1)-np.log(fc))/width)**2); y[i:i+w]+=np.fft.irfft(S,w)*win
    y=y[:n]; u=np.linspace(0,1,n); e=np.where(u<peak,(u/peak)**2,((1-u)/(1-peak))**1.6); return y*e
def mix(*parts,length=None):
    n=max(int(R*s)+len(x) for s,x,g in parts); y=np.zeros(n)
    for s,x,g in parts:
        i=int(R*s); y[i:i+len(x)]+=x*g/(np.abs(x).max() or 1)
    return y
def save(name,y):
    y=y/np.abs(y).max()*.8; f=int(R*.004); y[-f:]*=np.linspace(1,0,f)
    p=os.path.join(OUT,name+'.wav'); os.makedirs(os.path.dirname(p),exist_ok=True)
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
def one(x): return mix((0,x,1))
# pop
for i,(a,b) in enumerate(((300,900),(450,1300),(200,600)),1): save(f'pop/pop-{i}',one(tone(a,.14,b,tau=.035)))
save('pop/pop-dobel',mix((0,tone(350,.1,900,tau=.025),1),(.09,tone(500,.12,1400,tau=.03),.9)))
save('pop/gelembung',one(tone(250,.22,1100,tau=.07,a=.02)))
# klik
save('klik/klik-mouse',mix((0,noise(.02,2000,9000,.003),1),(.075,noise(.02,1500,7000,.003),.6)))
save('klik/klik-halus',one(tone(1800,.04,tau=.006,a=.001)))
save('klik/ketik-1',mix((0,noise(.05,800,6000,.008),1),(0,tone(180,.05,tau=.012),.6)))
save('klik/ketik-beruntun',mix(*[(s,noise(.05,800+rng.integers(400),6000,.008),rng.uniform(.6,1)) for s in np.cumsum(rng.uniform(.07,.16,12))]))
save('klik/saklar',mix((0,noise(.03,1000,5000,.004),.7),(.03,tone(900,.05,500,tau=.01),1)))
# whoosh
save('whoosh/whoosh-pendek',one(sweep(.3,500,4000)))
save('whoosh/whoosh-sedang',one(sweep(.55,250,3500)))
save('whoosh/whoosh-panjang',one(sweep(1.0,150,3000,peak=.65)))
save('whoosh/swipe-naik',one(sweep(.35,800,8000,.45,.7)))
save('whoosh/swipe-turun',one(sweep(.4,7000,500,.45,.3)))
# notifikasi dan aksen
def bell(f,d=.8,tau=.22): x=t(d); return sum(g*np.sin(2*np.pi*f*m*x)*np.exp(-x/(tau/k)) for m,g,k in ((1,1,1),(2.76,.35,2),(5.4,.15,3)))*np.minimum(x/.002,1)
save('notif/ding',one(bell(1320,1.2,.35)))
save('notif/notifikasi',mix((0,bell(880,.5,.12),1),(.11,bell(1175,.7,.2),1)))
save('notif/sukses',mix(*[(i*.09,bell(f,.7,.18),1) for i,f in enumerate((523,659,784,1047))]))
save('notif/salah',mix((0,tone(220,.18,tau=.2,h=.6),1),(.2,tone(165,.3,tau=.2,h=.6),1)))
save('notif/kilau',mix(*[(i*.055,bell(f,.5,.1),.9-i*.06) for i,f in enumerate((2093,2637,3136,3951,4186,5274))]))
# benda (untuk kolase)
save('benda/jepret-kamera',mix((0,noise(.05,1500,9000,.008),1),(.11,noise(.09,700,6000,.018),.9)))
save('benda/kertas-gesek',one(sweep(.45,3000,6000,.8,.4)*(1+.7*band(int(R*.45),0,40))))
save('benda/kertas-sobek',one(band(int(R*.5),1200,9000)*np.clip(band(int(R*.5),0,70)*2+1,0,None)*np.minimum(t(.5)/.03,1)*np.exp(-t(.5)/.25)))
save('benda/selotip',mix(*[(i*.012,noise(.02,2000,10000,.004),.4+i/40) for i in range(22)]))
save('benda/gedebuk',mix((0,tone(130,.3,50,tau=.08),1),(0,noise(.08,50,900,.015),.4)))
save('benda/boing',one(np.sin(2*np.pi*np.cumsum(220+160*np.sin(2*np.pi*13*t(.6))*np.exp(-t(.6)/.2))/R)*env(int(R*.6),.005,.18)))
save('benda/jatuh-turun',one(tone(1500,.5,250,tau=.4,a=.03)))
save('benda/naik-tegang',one(tone(150,1.2,1200,tau=3,a=.8,h=.3)))
