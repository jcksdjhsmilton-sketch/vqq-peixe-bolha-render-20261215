import re, unicodedata, difflib
from roteiro import ROTEIRO
def norm(s): return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFD",s.lower()))
def palavras():
    out=[]
    for i,f in enumerate(ROTEIRO):
        hl=False
        for tok in f.split():
            a=tok.count("*"); ini=hl or "*" in tok
            if a%2: hl=not hl
            out.append([tok.replace("*",""),i,ini])
    return out
def alinhar(rec, dur):
    """rec = [(palavra, ini, fim)] do Whisper; vazio = divide pelo tamanho das palavras."""
    P=palavras(); a="".join(norm(p[0]) for p in P)
    b=""; tb=[]
    for w,i,f in rec:
        n=norm(w)
        for k in range(len(n)): tb.append((i+(f-i)*k/len(n), i+(f-i)*(k+1)/len(n)))
        b+=n
    pos=[None]*len(a)
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(m.size): pos[m.a+k]=tb[m.b+k]
    achou=sum(p is not None for p in pos)/len(a)
    if achou<0.6: pos=[(dur*k/len(a),dur*(k+1)/len(a)) for k in range(len(a))]
    ult=0.0; c=0; tempos=[]
    for w,i,h in P:
        n=len(norm(w)); trecho=[p for p in pos[c:c+n] if p]; c+=n
        ini,fim=(trecho[0][0],trecho[-1][1]) if trecho else (ult,ult+0.06*n)
        ini=max(ini,ult); fim=max(fim,ini+0.08); ult=fim; tempos.append((w,ini,fim,h,i))
    linhas=[]
    for i in range(len(ROTEIRO)):
        ws=[list(x[:4]) for x in tempos if x[4]==i]
        linhas.append({"i":i+1,"ini":0.0 if i==0 else ws[0][1],"fim":ws[-1][2],"words":ws})
    return linhas, achou
CENAS=[("gancho",1),("build",2),("promessa",3),("boia",4),("musculo",6),("snack",7),("ovo",8),("quem",9),
       ("avo",10),("descida",12),("pressao",13),("gelatina",14),("patch",17),("bugcara",19),("rede",20),
       ("desmonta",21),("original",22),("revelacao",23),("loop",24)]
def timeline(linhas,dur,fps,samples):
    cenas=[]
    for k,(nome,L) in enumerate(CENAS):
        ini=linhas[L-1]["ini"]; fim=linhas[CENAS[k+1][1]-1]["ini"] if k+1<len(CENAS) else dur
        cenas.append({"id":nome,"ini":ini,"fim":fim,"f0":round(ini*fps),"f1":max(round(fim*fps),round(ini*fps)+1)})
    return {"fps":fps,"samples":samples,"dur":dur,"linhas":linhas,"cenas":cenas}
