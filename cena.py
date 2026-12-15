import bpy, sys, json, math, random, os
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
TL=json.load(open(args[0])); OUT=args[1]; MODO=args[2]
FPS=TL["fps"]; PI=math.pi
sc=bpy.context.scene
R=random.Random(7)

def lin(c): return tuple((v/255/12.92) if v/255<=0.04045 else (((v/255)+0.055)/1.055)**2.4 for v in c)
_m={}
def mat(cor,rough=0.8,emis=0.0,alpha=1.0,nome=None):
    k=nome or (cor,rough,emis,alpha)
    if k in _m: return _m[k]
    m=bpy.data.materials.new("m"); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]; c=(*lin(cor),1)
    b.inputs["Base Color"].default_value=c; b.inputs["Roughness"].default_value=rough
    b.inputs["Emission Color"].default_value=c; b.inputs["Emission Strength"].default_value=emis
    b.inputs["Alpha"].default_value=alpha
    _m[k]=m; return m

def obj(nome,verts,faces,mats,midx=None,parent=None,loc=(0,0,0)):
    me=bpy.data.meshes.new(nome); me.from_pydata(verts,[],faces); me.update()
    for m in mats: me.materials.append(m)
    if midx:
        for p,i in zip(me.polygons,midx): p.material_index=i
    o=bpy.data.objects.new(nome,me); sc.collection.objects.link(o); o.location=loc; o.parent=parent
    return o
def vazio(parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new("e",None); sc.collection.objects.link(o); o.parent=parent; o.location=loc; return o

def loft(aneis,mats,n=12,parent=None,loc=(0,0,0),jit=0.012,barriga=True):
    """aneis = (x, z_centro, meia_largura, meia_altura). mats=[pelo, pelo2, barriga]"""
    V=[];Fs=[];I=[]
    for x,cz,ry,rz in aneis:
        for k in range(n):
            a=2*PI*k/n
            V.append((x+R.uniform(-jit,jit), ry*math.cos(a)+R.uniform(-jit,jit), cz+rz*math.sin(a)+R.uniform(-jit,jit)))
    for r in range(len(aneis)-1):
        for k in range(n):
            a,b=r*n+k, r*n+(k+1)%n
            Fs.append((a,b,b+n,a+n))
            s=math.sin(2*PI*(k+.5)/n)
            I.append(2 if (barriga and len(mats)>2 and s<-0.45) else (1 if len(mats)>1 and R.random()<.3 else 0))
    Fs.append(tuple(range(n))[::-1]); I.append(0)
    Fs.append(tuple(range((len(aneis)-1)*n,len(aneis)*n))); I.append(0)
    return obj("loft",V,Fs,mats,I,parent,loc)

def tubo(p0,p1,r0,r1,m,parent=None,n=8):
    p0,p1=Vector(p0),Vector(p1); d=(p1-p0).normalized()
    u=d.orthogonal().normalized(); v=d.cross(u)
    V=[tuple(p+(u*math.cos(2*PI*k/n)+v*math.sin(2*PI*k/n))*r) for p,r in ((p0,r0),(p1,r1)) for k in range(n)]
    Fs=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]
    return obj("tubo",V,Fs,[m],parent=parent)

def ico(loc,r,m,sub=2,esc=(1,1,1),jit=0.0,parent=None):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    for v in bm.verts: v.co*=1+R.uniform(-jit,jit)
    me=bpy.data.meshes.new("i"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new("i",me); sc.collection.objects.link(o); o.location=loc; o.scale=esc; o.parent=parent
    return o

# ---------- cenário ----------
def mundo(cor,forca=0.85,sol=3.2,cor_sol=(255,240,215)):
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
    b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=(*lin(cor),1); b.inputs[1].default_value=forca
    l=bpy.data.lights.new("sol","SUN"); l.energy=sol; l.color=lin(cor_sol); l.angle=.05
    o=bpy.data.objects.new("sol",l); sc.collection.objects.link(o); o.rotation_euler=(math.radians(42),math.radians(22),0)

def terreno(c1,c2,plano=3.0,z=0.0,alt=.5):
    n=36; tam=60; V=[]; Fs=[]; I=[]
    for j in range(n+1):
        for i in range(n+1):
            x=-tam/2+tam*i/n; y=-tam/2+tam*j/n
            h=R.uniform(-.06,.02) if abs(y)<plano else R.uniform(0,alt)*min(1,(abs(y)-plano)/3)
            V.append((x+R.uniform(-.4,.4),y+R.uniform(-.4,.4),z+h-.03))
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i
            for f in ((a,a+1,a+n+2),(a,a+n+2,a+n+1)): Fs.append(f); I.append(R.randint(0,1))
    obj("chao",V,Fs,[mat(c1),mat(c2)],I)

def arvore(x,y,e,folha=(70,160,62),folha2=(104,190,70)):
    tubo((x,y,0),(x+R.uniform(-.2,.2),y,2.4*e),.22*e,.12*e,mat((116,78,48)))
    for i in range(4):
        ico((x+R.uniform(-.7,.7)*e,y+R.uniform(-.4,.4)*e,(2.5+R.uniform(0,.9))*e),R.uniform(.6,.95)*e,mat(folha if i%2 else folha2),2,(1,1,.75),.16)
def samambaia(x,y,e):
    for k in range(7):
        a=2*PI*k/7
        tubo((x,y,0),(x+math.cos(a)*.5*e,y+math.sin(a)*.5*e,.9*e),.03*e,.06*e,mat((52,138,74)),n=5)
        tubo((x+math.cos(a)*.5*e,y+math.sin(a)*.5*e,.9*e),(x+math.cos(a)*1.2*e,y+math.sin(a)*1.2*e,.55*e),.1*e,.005,mat((74,168,84)),n=4)
def pedra(x,y,e,cor=(150,146,140)): ico((x,y,e*.35),e,mat(cor),1,(1.2,1,.65),.28)
def morros(cor,y=20):
    for i in range(-4,5):
        x=i*4+R.uniform(-1,1); h=R.uniform(3.5,6.5)
        tubo((x,y+R.uniform(-2,3),-.2),(x,y,h),R.uniform(3,4.5),.2,mat(cor),n=7)

def camera(alvo,dist,az,el,lente=42):
    cam=sc.camera
    if not cam:
        c=bpy.data.cameras.new("c"); c.sensor_fit="VERTICAL"; c.sensor_height=36
        cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam
    cam.data.lens=lente; a,e=math.radians(az),math.radians(el); alvo=Vector(alvo)
    cam.location=alvo+dist*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(alvo-cam.location).to_track_quat("-Z","Y").to_euler()
def suave(u): u=max(0,min(1,u)); return u*u*(3-2*u)

# ---------- bichos (olham para +x) ----------
def placa(pts,m,parent):
    n=len(pts); V=[tuple(p) for p in pts]+[(x,y+.04,z) for x,y,z in pts]
    Fs=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    return obj("placa",V,Fs,[m],parent=parent)
def olho(root,x,y,z,r,palpebra):
    ico((x,y,z),r,mat((238,232,222),.3),2,parent=root)
    ico((x+r*.62,y*1.04,z-r*.1),r*.55,mat((14,10,18),.1),2,parent=root)
    ico((x+r*1.12,y*1.02,z+r*.18),r*.14,mat((255,255,255),emis=2.0),1,parent=root)
    if palpebra: tubo((x+r*.5,y-r,z+r*.55),(x+r*.5,y+r,z+r*.55),r*.3,r*.3,mat(palpebra),root)
def boca(root,pts,m,r=.05):
    for a,b in zip(pts,pts[1:]): tubo(a,b,r,r,m,root,6)

def bolha():
    """fora d'agua: derretido, narigao e boca caida"""
    root=vazio(); m=mat((232,164,162),.4); m2=mat((222,148,150),.4); m3=mat((240,184,176),.4)
    loft([(-1.6,.14,.18,.1),(-1.05,.3,.55,.28),(-.35,.55,1.0,.56),(.3,.72,1.08,.78),(.8,.72,.98,.74),(1.15,.57,.76,.55),(1.36,.42,.46,.34)],[m,m2,m3],16,root,jit=.02)
    ico((1.36,0,.82),.24,m2,2,(1,1,1.2),parent=root); ico((1.5,0,.6),.2,m2,2,(1,1.1,1.25),parent=root)
    for s in (-1,1):
        ico((.95,s*.68,.3),.33,m3,2,(1,1,.9),parent=root)
        olho(root,1.2,s*.38,1.04,.13,(214,138,142))
        placa([(.2,s*.95,.35),(.1,s*1.7,.04),(-.45,s*1.75,.04),(-.7,s*1.2,.06)],m2,root)
    boca(root,[(1.15,-.66,.14),(1.36,-.4,.34),(1.5,-.14,.43),(1.5,.14,.43),(1.36,.4,.34),(1.15,.66,.14)],mat((140,70,86),.3),.065)
    return root
def peixe(espinho=False):
    """de verdade; com espinho = o avo de agua rasa"""
    root=vazio()
    cores=((150,104,66),(128,84,54),(214,180,128)) if espinho else ((182,160,166),(166,142,152),(214,196,196))
    m,m2,m3=[mat(x,.65) for x in cores]; f=mat((196,124,70) if espinho else (142,122,140),.6)
    k=.82 if espinho else 1.0
    loft([(x,z,ry*k,rz*k+(1-k)*.02) for x,z,ry,rz in ((-1.75,.92,.05,.14),(-1.35,.92,.13,.19),(-.75,.9,.34,.36),(-.05,.92,.6,.56),(.55,.92,.74,.66),(1.02,.9,.67,.58),(1.32,.86,.46,.41),(1.47,.83,.18,.18))],[m,m2,m3],14,root)
    for s in (-1,1):
        olho(root,1.1,s*.5*k,1.14,.13,None)
        placa([(.45,s*.72*k,.75),(.15,s*1.35,1.0),(-.3,s*1.4,.65),(-.25,s*1.05,.42),(.2,s*.75*k,.5)],f,root)
    placa([(-1.65,0,.95),(-2.35,0,1.45),(-2.5,0,1.05),(-2.45,0,.7),(-2.25,0,.45),(-1.65,0,.85)],f,root)
    placa([(.3,0,1.45),(-.05,0,1.85),(-.6,0,1.72),(-1.15,0,1.4),(-1.0,0,1.15)],f,root)
    boca(root,[(1.1,-.55*k,.72),(1.37,-.33*k,.68),(1.52,0,.67),(1.37,.33*k,.68),(1.1,.55*k,.72)],mat((100,66,80),.4),.04)
    esp=[]
    if espinho:
        for x,z in ((.85,1.45),(.45,1.5),(.05,1.45),(-.35,1.35),(-.75,1.22)):
            esp.append(tubo((x,0,z),(x-.25,0,z+.55),.09,.004,mat((240,224,180),.4),root,6))
        for s in (-1,1):
            for x in (.9,.6): esp.append(tubo((x,s*.55,1.2),(x-.35,s*1.0,1.5),.07,.003,mat((240,224,180),.4),root,6))
    return root,esp

def cubo(x0,y0,z0,x1,y1,z1,m):
    V=[(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)]
    obj("cubo",V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],[m])
def barco():
    mundo((160,212,245))
    obj("mar",[(-70,-70,-.9),(70,-70,-.9),(70,70,-.9),(-70,70,-.9)],[(0,1,2,3)],[mat((44,134,190),.15)])
    for i in range(18):
        y=-6+i*.6; cubo(-5,y,-.3,5,y+.56,-.02,mat(R.choice(((186,128,66),(170,114,58),(198,142,78)))))
    for i in range(-4,5): tubo((i*1.2,4.7,0),(i*1.2,4.7,1.1),.09,.09,mat((134,88,48)))
    for i in range(-5,4): tubo((-4.9,i*1.2,0),(-4.9,i*1.2,1.1),.09,.09,mat((134,88,48)))
    tubo((-4.9,4.7,1.1),(5,4.7,1.1),.12,.12,mat((214,176,114))); tubo((-4.9,-6,1.1),(-4.9,4.7,1.1),.12,.12,mat((214,176,114)))
    cubo(-3.9,1.8,0,-2.8,2.9,1.0,mat((156,102,52)))
    for x,y,z in ((-30,14,5),(-22,30,8),(-8,40,6)):
        for dx in (-1.4,0,1.5): ico((x+dx,y,z),1.3 if dx==0 else .9,mat((255,255,255),.9,.35),2,(1,1,.65),.12)
def area(loc,forca,cor):
    l=bpy.data.lights.new("a","AREA"); l.energy=forca; l.size=4; l.color=lin(cor)
    o=bpy.data.objects.new("a",l); sc.collection.objects.link(o); o.location=loc
def fundo_mar():
    mundo((8,32,66),.9,1.4,(150,205,255)); terreno((34,58,90),(44,72,106),3,-.8)
    area((1,-2,5),220,(140,200,255))
    for i in range(30):
        a=R.uniform(0,6.28); d=R.uniform(5,13); pedra(d*math.cos(a),d*math.sin(a),R.uniform(.3,.8),(54,80,112))
    for i in range(34):
        a=R.uniform(0,6.28); d=R.uniform(4,10); x,y=d*math.cos(a),d*math.sin(a)
        cor=mat(R.choice(((50,230,210),(200,110,255),(255,110,170))),.5,1.6)
        tubo((x,y,-.8),(x+R.uniform(-.3,.3),y,R.uniform(-.1,.8)),.07,.02,cor,n=5)
    neve=[ico((R.uniform(-6,6),R.uniform(-5,6),R.uniform(-.5,6)),.022,mat((190,232,255),emis=2.0),1) for i in range(110)]
    def cai(vel=.3):
        for o in neve: o.location.z=((o.location.z+.5-vel/FPS)%6.5)-.5
    return cai
def raso():
    mundo((76,188,214),1.0,2.8,(220,250,255)); terreno((214,190,130),(228,204,144),3,-.7)
    for i in range(46):
        x,y=R.uniform(-8,8),R.choice((R.uniform(2,8),R.uniform(-6,-3)))
        if R.random()<.7:
            for k in range(3): tubo((x+k*.1,y,-.7+k*.6),(x-k*.1,y,0+k*.6),.09,.07,mat((48,156,90)),n=5)
        else: pedra(x,y,R.uniform(.25,.6),(150,140,130))
def cor_mundo(a,b,k):
    sc.world.node_tree.nodes["Background"].inputs[0].default_value=(*[x+(y-x)*k for x,y in zip(lin(a),lin(b))],1)
def balao():
    g=vazio(); ico((0,0,0),.5,mat((255,86,74),.2),3,(1,1,1.2),parent=g)
    tubo((0,0,-.58),(0,0,-.72),.03,.12,mat((255,86,74)),g); tubo((0,0,-.72),(.15,0,-1.4),.015,.015,mat((240,240,240)),g,4)
    return g
def camarao():
    g=vazio(); m=mat((255,136,66),.4,.9)
    for i in range(6): ico((-.11*i,0,.11*math.sin(i*.6)),.12-.013*i,m,1,parent=g)
    for s in (-.08,.08): tubo((0,s,0),(.4,s*3,.2),.014,.003,m,g,4)
    return g
def tamboril():
    g=vazio(); m=mat((86,62,58),.7); d=mat((250,244,224),.3)
    ico((0,0,.9),.85,m,2,(1.1,1,.95),.1,parent=g)
    for i in range(9):
        y=-.56+i*.14; tubo((.84,y,.55),(.95,y,.86),.06,.003,d,g,5); tubo((.86,y,1.06),(.93,y,.82),.05,.003,d,g,5)
    for s in (-1,1): olho(g,.74,s*.42,1.38,.14,(60,40,38))
    boca(g,[(.3,0,1.68),(.7,0,2.3),(1.3,0,2.25)],m,.035); ico((1.36,0,2.15),.13,mat((130,255,220),.3,5.0),2,parent=g)
    return g

def ambiente_peixe(vel=.3):
    cai=fundo_mar(); P,_=peixe()
    def f(t,z=.25):
        cai(vel); P.location.z=z+.12*math.sin(t*2.6); j=.04*math.sin(t*8); P.scale=(1+j,1,1-j)
    return P,f

# ---------- cenas ----------
INI=((.2,0,.7),10.0,50,14)   # primeiro quadro = ultimo (loop)
def c_gancho():
    barco(); P=bolha()
    def upd(t,u):
        j=.035*math.sin(t*9); P.scale=(1+j,1+j,1-j); camera(INI[0],10.0-2.2*suave(u),50-6*u,14)
    return upd
def c_build():
    barco(); P=bolha()
    def upd(t,u):
        j=.03*math.sin(t*7); P.scale=(1,1+j,1-j); camera((.9,0,.7),6.6-.8*u,78-16*u,9,55)
    return upd
def c_promessa():
    barco(); P=bolha()
    pingo=ico((1.62,.05,.4),.07,mat((150,220,255),.1,.5),2,(1,1,1.6))
    def upd(t,u):
        pingo.location.z=.5-.45*((t*.9)%1); camera((.2,0,.7),9.4-1.5*u,20+40*suave(u),18)
    return upd
def c_boia():
    P,f=ambiente_peixe(); b=balao()
    def upd(t,u):
        k=suave((u-.25)/.3); f(t,.25+.35*suave((u-.6)/.4))
        b.location=(.2,-1.6-2.5*k,1.9+2.5*k); b.scale=(1-.85*k,)*3; b.rotation_euler=(t*3*k,t*5*k,0)
        camera((0,-.3,1.3),11-1.2*u,-68+6*u,12)
    return upd
def c_musculo():
    P,f=ambiente_peixe()
    def upd(t,u):
        f(t); j=.13*math.sin(t*13)*(1-.5*u); P.scale=(1-j*.5,1+j,1-j); camera((-.3,0,.9),9.5-1.5*u,-80+10*u,8)
    return upd
def c_snack():
    P,f=ambiente_peixe(); cs=[camarao() for i in range(3)]
    def upd(t,u):
        f(t)
        for i,o in enumerate(cs):
            q=(t*.8+i/3)%1; o.location=(4.2-2.7*q,-.5*(1-q),1.7-.85*q); o.scale=(1.2-suave((q-.75)/.25),)*3; o.rotation_euler.z=PI
        camera((.9,0,1.0),11-u,-38,16)
    return upd
def c_ovo():
    P,f=ambiente_peixe()
    for i in range(110):
        a=R.uniform(0,6.28); d=math.sqrt(R.random())*1.5
        ico((d*math.cos(a)*1.2,d*math.sin(a),-.62+.45*(1-d/1.5)+R.uniform(0,.1)),.13,mat((255,150,170),.3,.5),2)
    def upd(t,u):
        f(t,.9-.95*suave(u*2)); P.rotation_euler.y=.05*math.sin(t*5); camera((-.2,0,.6),10-1.5*u,-62,20)
    return upd
def c_quem():
    P,f=ambiente_peixe()
    def upd(t,u): f(t); camera((0,0,1.0),6.5+7*suave(u),-90+25*u,6+22*u)
    return upd
def c_avo():
    raso(); P,_=peixe(True)
    bolhas=[ico((R.uniform(-4,4),R.uniform(-2,3),R.uniform(0,4)),R.uniform(.03,.08),mat((220,248,255),.1,.5,.5),2) for i in range(30)]
    def upd(t,u):
        P.location=(-1.4+1.6*suave(u),0,.25+.12*math.sin(t*5)); P.rotation_euler.z=.14*math.sin(t*7)
        for b in bolhas: b.location.z=(b.location.z+.8/FPS)%4
        camera((.1,0,1.1),10.5-2*suave(u),48-12*u,10)
    return upd
def c_descida():
    raso(); P,_=peixe(True)
    def upd(t,u):
        cor_mundo((76,188,214),(8,32,66),suave(u))
        P.rotation_euler.y=.45; P.location=(-.8+1.4*u,0,1.4-1.3*suave(u)); P.rotation_euler.z=.1*math.sin(t*8)
        camera((0,0,1.2),10.5,30,9+14*u)
    return upd
def c_pressao():
    cai=fundo_mar(); P,_=peixe(True); setas=[]
    m=mat((70,180,255),.3,3.0)
    for x in (-1.5,0,1.5):
        g=vazio(loc=(x,0,3.4)); tubo((0,0,.9),(0,0,.25),.09,.09,m,g); tubo((0,0,.3),(0,0,-.25),.28,.004,m,g); setas.append(g)
    def upd(t,u):
        cai(); k=max(0,math.sin(t*7)); P.location.z=.2-.1*k; P.scale=(1+.14*k,1+.14*k,1-.25*k)
        for g in setas: g.location.z=3.3-.75*k
        camera((0,0,1.5),11-u,28,10)
    return upd
def c_gelatina():
    cai=fundo_mar(); V,esp=peixe(True); N,_=peixe(); b=balao()
    base=[o.location.copy() for o in esp]
    def upd(t,u):
        cai(); novo=u>.62
        for o in [V]+list(V.children): o.hide_render=novo
        for o in [N]+list(N.children): o.hide_render=not novo
        k=suave((u-.05)/.25); b.location=(0,-1.3-3*k,2.0+2*k); b.scale=(1-.9*k,)*3
        q=max(0,u-.33)*3
        for i,o in enumerate(esp): o.location=base[i]+Vector((-.3*q,(.4 if i%2 else -.4)*q,-2.5*q*q))
        j=.16*math.sin(t*14)*suave((u-.62)/.1)*(1.4-u); N.scale=(1+j,1,1-j); N.location.z=V.location.z=.25
        camera((0,0,1.2),10.5,-72+14*u,11)
    return upd
def c_patch():
    P,f=ambiente_peixe(); cubos=[(ico((0,0,0),.14,mat((60,160,255),.3,2.5),1),2*PI*i/16) for i in range(16)]
    def upd(t,u):
        f(t)
        for o,a in cubos: o.location=(2.1*math.cos(a+t*2),1.7*math.sin(a+t*2),-.2+((t*.9+a)%2.6)); o.rotation_euler=(t*3,a,t)
        camera((-.2,0,1.0),12-1.5*u,-68+16*u,14)
    return upd
def c_bugcara():
    barco(); P=bolha()
    def upd(t,u):
        g=(t%.6)<.14; P.location.y=R.uniform(-.16,.16) if g else 0; P.scale=(1,1.25 if g else 1,1)
        camera((.9,0,.7),8.5-3*suave(u),66,11,55)
    return upd
def c_rede():
    cai=fundo_mar(); P,_=peixe(); g=vazio(); m=mat((232,214,164),.7,.3)
    def z(x,y): return min((x*x+y*y)*.3,1.9)
    for i in range(-4,5):
        for j in range(-4,4):
            a,b,c=i*.55,j*.55,(j+1)*.55
            tubo((a,b,z(a,b)),(a,c,z(a,c)),.022,.022,m,g,4); tubo((b,a,z(b,a)),(c,a,z(c,a)),.022,.022,m,g,4)
    for sx in (-1,1):
        for sy in (-1,1): tubo((sx*2.2,sy*2.2,1.9),(0,0,4.2),.035,.035,m,g,5)
    tubo((0,0,4.2),(0,0,14),.06,.06,m,g,6)
    def upd(t,u):
        cai(1.5*u); sobe=3.5*suave((u-.4)/.6); g.location.z=-3+2.9*suave(u/.4)+sobe
        P.location.z=.25+sobe; P.rotation_euler.y=.25*math.sin(t*9)*suave((u-.4)/.2)
        cor_mundo((8,32,66),(60,150,200),suave((u-.4)/.6)); camera((0,0,1.3+sobe*.7),12,-64,8)
    return upd
def c_desmonta():
    barco(); N,_=peixe(); B=bolha()
    pedacos=[(ico((0,0,.8),R.uniform(.07,.14),mat((60,160,255),.3,2.5),1),R.uniform(0,6.28),R.uniform(1.5,3.2)) for i in range(34)]
    def upd(t,u):
        antes=u<.5; k=suave(u/.5)
        for o in [N]+list(N.children): o.hide_render=not antes
        for o in [B]+list(B.children): o.hide_render=antes
        N.location.z=-.3; N.scale=(1+.25*k,1+.5*k,1-.45*k); N.location.y=R.uniform(-.07,.07)*k
        v=suave((u-.5)/.25); B.scale=(.85+.15*v,.85+.15*v,1.4-.4*v)
        q=max(0,u-.5)*2
        for o,a,r in pedacos:
            o.hide_render=antes; o.location=(r*q*1.6*math.cos(a),r*q*math.sin(a),.8+r*q-2.4*q*q)
        camera((0,0,.8),10.5-u,-60+115*suave((u-.35)/.3),13)
    return upd
def c_original():
    P,f=ambiente_peixe()
    def upd(t,u):
        f(t); P.rotation_euler.z=PI*(1-suave(u/.45)); camera((.2,0,1.0),10.5-2.8*suave(u),52,10)
    return upd
def c_revelacao():
    P,f=ambiente_peixe(); ouro=mat((255,205,60),.3,1.8)
    tubo((0,0,-.9),(0,0,-.35),2.4,2.2,mat((90,104,140)),n=24)
    for i in range(44): ico((2.25*math.cos(2*PI*i/44),2.25*math.sin(2*PI*i/44),-.3),.07,ouro,1)
    br=[(ico((0,0,0),R.uniform(.04,.09),ouro if i%2 else mat((60,170,255),.3,3.0),1),R.uniform(0,6.28),R.uniform(1.6,3),R.random()) for i in range(70)]
    def upd(t,u):
        f(t,.25+.3*math.sin(PI*min(1,t/.6)))
        for o,a,r,q in br: o.location=(r*math.cos(a+t*.6),r*math.sin(a+t*.6),-.2+3.2*((t*.55+q)%1))
        camera((0,0,.9),11.5-2.5*suave(u),38+18*u,14)
    return upd
def c_loop():
    barco(); P=bolha(); T=tamboril(); T.rotation_euler.z=.25
    def upd(t,u):
        entra=suave(u/.3); sai=suave((u-.7)/.25)
        T.location=(-.2,3.4-1.2*entra+5*sai,0); T.rotation_euler.z=-1.25
        j=.035*math.sin(t*9)*(1-sai); P.scale=(1+j,1+j,1-j)
        k=suave((u-.6)/.4); camera((.2-0*k,.8*(1-k),.7+.2*(1-k)),10+2.5*(1-k),50+22*(1-k),14)
    return upd

CENAS={k[2:]:v for k,v in list(globals().items()) if k.startswith("c_")}

def config():
    sc.render.engine="CYCLES"
    c=sc.cycles
    if os.environ.get("BLENDER_CPU", "0") == "1":
        c.device="CPU"
    else:
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="CUDA"; pr.get_devices()
        gpus=[d for d in pr.devices if d.type=="CUDA"]
        for d in pr.devices: d.use=d.type=="CUDA"
        if not gpus: raise SystemExit("SEM GPU: troque o ambiente para T4 ou use BLENDER_CPU=1")
        c.device="GPU"
    c.samples=TL["samples"]; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
    if os.environ.get("BLENDER_CPU", "0") == "1":
        c.use_denoising=False
    else:
        c.use_denoising=True
        try: c.denoiser="OPENIMAGEDENOISE"
        except Exception: pass
        try: c.denoising_use_gpu=True
        except Exception: pass
    c.max_bounces=4; c.transparent_max_bounces=24
    r=sc.render; r.resolution_x,r.resolution_y=720,1280; r.use_persistent_data=True
    r.image_settings.file_format="PNG"; sc.view_settings.view_transform="Standard"

def limpa():
    for col in (bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.worlds):
        for x in list(col): col.remove(x)
    _m.clear()

def salva(nome):
    tmp=os.path.join(OUT,"_tmp.png"); sc.render.filepath=tmp
    bpy.ops.render.render(write_still=True); os.replace(tmp,os.path.join(OUT,nome))

limpa()
for n,s in enumerate(TL["cenas"]):
    f0,f1=s["f0"],s["f1"]
    quadros=[(f0+f1)//2] if MODO=="preview" else [f for f in range(f0,f1) if not os.path.exists(os.path.join(OUT,f"q{f:05d}.png"))]
    if not quadros: continue
    limpa(); R.seed(100+n); config()
    upd=CENAS[s["id"]]()
    for f in quadros:
        t=(f-f0)/FPS; upd(t,(f-f0)/max(1,f1-f0-1))
        salva(f"p_{n:02d}_{s['id']}.png" if MODO=="preview" else f"q{f:05d}.png")
    print("CENA OK",s["id"],len(quadros),flush=True)
