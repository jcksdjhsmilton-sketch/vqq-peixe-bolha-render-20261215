import numpy as np, wave
SR=48000
def _t(d): return np.arange(int(SR*d))/SR
def nota(f,d,queda):
    t=_t(d); s=np.sin(2*np.pi*f*t)+.22*np.sin(2*np.pi*2*f*t)*np.exp(-t*9)+.07*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*14)
    return s*np.minimum(1,t/.008)*np.exp(-t*queda)*np.minimum(1,(d-t)/.03)
def poe(base,x,ini,vol=1.0):
    i=int(max(0,ini)*SR); j=min(len(base),i+len(x))
    if j>i: base[i:j]+=x[:j-i]*vol
def norma(x): return x/np.max(np.abs(x))
def deu_certo():
    """Acorde subindo (mi maior), grave macio e eco curto."""
    x=np.zeros(int(SR*1.4))
    for f,ini,q,v in ((659.25,0,6,.8),(830.61,.065,6,.75),(987.77,.13,5,.8),(1318.51,.21,3.4,1.0)):
        poe(x,nota(f,1.0,q),ini,v)
    t=_t(.25); poe(x,np.sin(2*np.pi*(95*t-80*t*t))*np.exp(-t*16)*np.minimum(1,t/.006),0,.9)
    seco=x.copy()
    for atraso,v in ((.09,.22),(.17,.13),(.29,.07)): poe(x,seco,atraso,v)
    return norma(x)
def subida(d=.7):
    t=_t(d); fase=2*np.pi*(320*t+(880-320)*t*t/(2*d))
    return norma((np.sin(fase)+.3*np.sin(1.5*fase))*(t/d)**2*np.minimum(1,(d-t)/.04))
def toque():
    x=np.zeros(int(SR*.3)); poe(x,nota(987.77,.14,22),0,.8); poe(x,nota(1318.51,.22,18),.055); return norma(x)

def eventos(tl):
    """[(instante, som, volume)] tirados da sincronia."""
    L=tl["linhas"]; rev=L[22]["words"][-1][1]
    ev=[(rev-.7,subida(),.05),(rev,deu_certo(),.22),(L[23]["ini"],toque(),.08)]
    for n in (4,5,8,17): ev.append((L[n-1]["ini"],toque(),.06))
    l=L[21]; ev.append((l["ini"]+.45*(l["fim"]-l["ini"]),toque(),.08))
    return ev
def grava(arq,x):
    with wave.open(arq,"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes())
def misturar(voz_wav,saida,tl,volume=1.0):
    """voz_wav: mono, 48 kHz, 16 bits."""
    with wave.open(voz_wav) as w:
        assert w.getframerate()==SR and w.getnchannels()==1
        x=np.frombuffer(w.readframes(w.getnframes()),"<i2").astype(np.float64)/32768
    for ini,som,vol in eventos(tl): poe(x,som,ini,vol*volume)
    pico=np.max(np.abs(x))
    if pico>.95: x*=.95/pico
    grava(saida,x)
