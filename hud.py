from PIL import Image, ImageDraw, ImageFont
import os, random
W, H = 1080, 1920
AZUL=(60,160,255,255); CLARO=(130,205,255,255); FUNDO=(10,26,52,215); BRANCO=(245,250,255,255)
AMARELO=(255,212,50,255); VERM=(255,95,95,255); CINZA=(120,140,170,255)
PIX="/content/PressStart2P.ttf"; MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
if not os.path.exists(MONO): MONO="/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
_c={}
def F(n,pix=False):
    k=(n,pix)
    if k not in _c: _c[k]=ImageFont.truetype(PIX if pix and os.path.exists(PIX) else MONO,n)
    return _c[k]
def caixa(d,x0,y0,x1,y1):
    d.rectangle([x0,y0,x1,y1],fill=FUNDO,outline=AZUL,width=3)
    d.rectangle([x0-6,y0-6,x0+8,y0+8],fill=AZUL)
def centro(d,y,t,n,cor,pix=False,cx=W//2,larg=940):
    while d.textlength(t,font=F(n,pix))>larg and n>14: n-=2
    d.text((cx,y),t,font=F(n,pix),fill=cor,anchor="ma")

def topo(d,nome,lv,hp,arm,era):
    caixa(d,30,110,470,240)
    d.text((48,122),nome,font=F(30),fill=BRANCO); d.text((452,122),lv,font=F(30),fill=AMARELO,anchor="ra")
    for y,rot,v in ((172,"HP",hp),(205,"ARM",arm)):
        d.text((48,y),rot,font=F(20),fill=CLARO)
        d.rectangle([105,y+3,450,y+19],fill=(20,45,85,255))
        if v: d.rectangle([105,y+3,105+int(345*v),y+19],fill=AZUL)
    caixa(d,610,110,1050,175); centro(d,127,era,28,BRANCO,cx=830,larg=420)

def chat(d,msgs):
    caixa(d,70,290,1010,590)
    d.text((100,312),"CHAT DO SERVIDOR",font=F(30),fill=CLARO)
    for i,m in enumerate(msgs):
        d.text((100,375+i*50),m,font=F(31),fill=VERM if m.startswith("[") else BRANCO)

def banner(d,nome,sub,tit="NOVA BUILD REGISTRADA",extra=None):
    caixa(d,90,290,990,520)
    centro(d,310,tit,28,CLARO); centro(d,365,nome,56,BRANCO,True,larg=860); centro(d,460,sub,28,AMARELO)
    if extra: centro(d,535,extra,24,BRANCO)

def painel(d,tam,chaves):
    caixa(d,60,290,720,420+62*len(chaves))
    d.text((85,305),"CRIAR BUILD // ??????",font=F(28),fill=CLARO)
    d.text((85,355),"TAMANHO",font=F(27),fill=BRANCO); d.text((695,355),f"{tam}%",font=F(27),fill=CLARO,anchor="ra")
    d.rectangle([85,395,695,405],fill=(20,45,85,255)); d.rectangle([85,395,85+int(610*tam/100),405],fill=AZUL)
    for i,(nome,on,novo) in enumerate(chaves):
        y=425+62*i
        d.text((85,y+8),nome,font=F(29),fill=AMARELO if novo else BRANCO)
        d.rectangle([590,y,695,y+46],fill=AZUL if on else (20,45,85,255),outline=AMARELO if novo else CINZA,width=3)
        d.text((642,y+9),"ON" if on else "OFF",font=F(27),fill=BRANCO if on else CINZA,anchor="ma")

def dica(d,n,texto):
    caixa(d,60,290,1020,510)
    d.text((90,310),"QUAL É A CARA REAL???",font=F(29),fill=CLARO)
    d.text((990,310),f"DICA {n}/3",font=F(29),fill=AMARELO,anchor="ra")
    for i in range(3):
        d.rectangle([90+i*60,370,135+i*60,415],fill=AZUL if i<n else None,outline=AZUL,width=4)
    centro(d,445,texto,34,BRANCO)

def linha_tempo(d,no,texto):
    y=1590; xs=[110,540,900]; rot=["AVÔ","DESCIDA","FUNDO"]
    centro(d,y-70,texto,30,CLARO)
    d.line([xs[0],y,xs[-1],y],fill=AZUL,width=7)
    for i,x in enumerate(xs):
        r=28 if i==no else 17
        d.ellipse([x-r,y-r,x+r,y+r],fill=CLARO if i==no else FUNDO,outline=AZUL,width=5)
        d.text((x,y+38),rot[i],font=F(23),fill=CLARO,anchor="ma")

def legenda(d,palavras):
    n=50; f=F(n,True); esp=f.getlength(" ")
    while max(f.getlength(p[0].upper()) for p in palavras)>940: n-=2; f=F(n,True); esp=f.getlength(" ")
    linhas=[[]]; larg=0
    for t,hl in palavras:
        w=f.getlength(t.upper())
        if linhas[-1] and larg+esp+w>940: linhas.append([]); larg=0
        linhas[-1].append((t.upper(),hl,w)); larg+=w+(esp if larg else 0)
    y=1300
    for l in linhas:
        x=(W-sum(p[2] for p in l)-esp*(len(l)-1))/2
        for t,hl,w in l:
            d.text((x,y),t,font=f,fill=AMARELO if hl else BRANCO,stroke_width=8,stroke_fill=(0,0,0,255))
            x+=w+esp
        y+=n+28

def blocos(words):
    out=[]; g=[]
    for w in words:
        g.append(w)
        if len(g)>=3 or w[0][-1] in ".,:?!": out.append(g); g=[]
    if g: out.append(g)
    return out

def ficha(d,k):
    y=290-int(40*(1-k))
    d.rectangle([52,y-8,1028,y+488],outline=AMARELO,width=8)
    caixa(d,60,y,1020,y+480)
    centro(d,y+25,"BUILD LENDÁRIA DESBLOQUEADA",33,AMARELO)
    centro(d,y+90,"PEIXE-BOLHA",72,BRANCO,True,larg=900)
    for i,nome in enumerate(("GELATINA","FLUTUA","SEM BOIA","CHOCA OVO","COME PARADO","LV.99")):
        x=100+(i%2)*460; yy=y+210+(i//2)*85
        d.rectangle([x,yy,x+420,yy+62],fill=(20,60,120,255),outline=AZUL,width=3)
        d.text((x+210,yy+15),nome,font=F(30),fill=BRANCO,anchor="ma")

def overlay(t, tl):
    """HUD completo no instante t (segundos)."""
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    linhas=tl["linhas"]
    L=1
    for l in linhas:
        if t>=l["ini"]: L=l["i"]
    l=linhas[L-1]; p=(t-l["ini"])/max(0.1,l["fim"]-l["ini"])   # progresso dentro da fala
    rev=linhas[22]["words"][-1][1]   # instante em que o nome é falado
    # topo
    if L in (11,12,13): nome,lv,hp,arm="AVÔ ESPINHUDO","LV.1",.4,.7
    elif (L==23 and t>=rev) or L>23: nome,lv,hp,arm="PEIXE-BOLHA","LV.99",1.0,.1
    else: nome,lv,hp,arm="??????","LV.??",(0 if L<4 else .7),0
    era="ERA: ANTIGA" if 10<=L<=12 else "FUNDO: 900 M" if (13<=L<=18 or L in (20,22)) else "ERA: HOJE"
    topo(d,nome,lv,hp,arm,era)
    # slot central
    if L<=2:
        msgs=["[SERVIDOR] 9.999 REPORTS: FEIURA","TUBARÃO_01: NEM EU MORDO","POLVO_01: APAGA ESSA SKIN","??????: EU TAVA DE BOA..."]
        chat(d,msgs[:min(4,1+int(t/0.7))])
    elif L==3: banner(d,"??????","STATUS: AMASSADO")
    elif 4<=L<=9:
        painel(d,15,[("BOIA DE AR",False,L==4),("FLUTUA",L>=5,L==5),("MÚSCULO",False,L==6),("COME PARADO",L>=7,L==7),("CHOCA OVO",L>=8,L==8),("???",False,L==9)])
    elif L==10: dica(d,1,"O AVÔ NÃO ERA ASSIM")
    elif L in (11,12): banner(d,"AVÔ ESPINHUDO","PARENTE ANTIGO DO ??????",extra="APARÊNCIA: HIPÓTESE")
    elif L==13: dica(d,2,"TEM A VER COM PRESSÃO")
    elif 14<=L<=16:
        painel(d,15,[("BOIA DE AR",False,L==14),("ESPINHÃO",L<15,L==15),("MÚSCULO",False,L==15),("GELATINA",L>=16,L==16)])
    elif L in (17,18): banner(d,"NÃO É BUG","É BUILD DO FUNDO",tit="NOTAS DO SERVIDOR")
    elif L==19: dica(d,3,"A FOTO É AQUI EM CIMA")
    elif L in (20,21): banner(d,"PRESSÃO: 0","BUILD DESMONTANDO...",tit="ERRO CRÍTICO")
    elif L==22: banner(d,"??????","ASSIM ELE É LÁ EMBAIXO",tit="BUILD ORIGINAL")
    elif L==23:
        if t>=rev: ficha(d,min(1,(t-rev)/.18))
        else: banner(d,"??????","DESBLOQUEANDO...",tit="BUILD SECRETA")
    elif L==24:
        banner(d,"+ INSCREVER","PRÓXIMA BUILD: O TAMBORIL",tit="DESBLOQUEIE A PARTE 2")
    # linha do tempo
    if 10<=L<=16:
        no=0 if L<=11 else 1 if L==12 else 2
        linha_tempo(d,no,["HÁ MILHÕES DE ANOS","DESCENDO O MAPA","LÁ NO FUNDO"][no])
    # glitch
    if L==1 and (t%1.1)<0.12:
        r=random.Random(int(t*30))
        for _ in range(7):
            y=r.randint(650,1150); x=r.randint(0,700)
            d.rectangle([x,y,x+r.randint(150,500),y+r.randint(5,22)],fill=(60,200,255,150))
    # legenda
    bl=[b for li in linhas for b in blocos(li["words"])]
    atual=None
    for b in bl:
        if t>=b[0][1]: atual=b
    if atual and t<=atual[-1][2]+0.35: legenda(d,[(w[0],w[3]) for w in atual])
    return im
