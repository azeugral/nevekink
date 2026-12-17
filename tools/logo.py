"""Logotipo: New Rocker (OFL) redesenhada: floreio do N espelhado no k final e estrela da moldura dele no pingo do i."""
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon,box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity as A
import numpy as np
f=TTFont('fontes/NewRocker-Regular.ttf');gs=f.getGlyphSet();cm=f.getBestCmap()
def polys(ch):
    p=DecomposingRecordingPen(gs);gs[cm[ord(ch)]].draw(p);C=[];c=[]
    for op,a in p.value:
        if op=='moveTo':c=[a[0]]
        elif op=='lineTo':c.append(a[0])
        elif op=='curveTo':
            p0=np.array(c[-1]);a=[np.array(q) for q in a]
            for t in np.linspace(0,1,17)[1:]:c.append(tuple((1-t)**3*p0+3*(1-t)**2*t*a[0]+3*(1-t)*t*t*a[1]+t**3*a[2]))
        elif op=='qCurveTo':
            pts=[np.array(q) for q in a];p0=np.array(c[-1])
            for k in range(len(pts)-1):
                p1=pts[k];p2=pts[k+1] if k==len(pts)-2 else (pts[k]+pts[k+1])/2
                for t in np.linspace(0,1,13)[1:]:c.append(tuple((1-t)**2*p0+2*(1-t)*t*p1+t*t*p2))
                p0=p2
        elif op in('closePath','endPath'):C.append(c)
    P=[Polygon(q).buffer(0) for q in C];P.sort(key=lambda q:-q.area);r=P[0]
    for q in P[1:]: r=r.difference(q) if P[0].contains(q.representative_point()) else r.union(q)
    return r,gs[cm[ord(ch)]].width
def estrela(x,y,R,k=.13):
    p=[]
    for a in range(4):
        for t in np.linspace(0,1,14)[:-1]:
            t0=a*np.pi/2;v0=np.array([np.cos(t0),np.sin(t0)]);v1=np.array([np.cos(t0+np.pi/2),np.sin(t0+np.pi/2)]);m=(v0+v1)*k
            q=(1-t)**2*v0+2*(1-t)*t*m+t*t*v1;p.append((x+q[0]*R,y+q[1]*R*1.35))
    return Polygon(p)
x=0;G=[];nome='Nevekink';pos=[]
for i,c in enumerate(nome):
    g,w=polys(c);
    if c=='i':
        ps=sorted(g.geoms,key=lambda q:q.bounds[3]) if g.geom_type=='MultiPolygon' else [g]
        b=ps[-1].bounds;G.append(A.translate(ps[0],x,0));G.append(estrela(x+(b[0]+b[2])/2,(b[1]+b[3])/2+45,150))
    else:G.append(A.translate(g,x,0))
    pos.append((x,w));x+=w-6
U=unary_union(G);N=G[0];print('N',N.bounds,'k',G[-1].bounds,'U',U.bounds)
b=N.bounds;kx=G[-1].bounds
# rabo do N: tudo abaixo da linha de base
rabo=N.intersection(box(b[0],b[1]-5,b[2]+5,12))
rabo=max(rabo.geoms,key=lambda q:q.bounds[2]) if rabo.geom_type=='MultiPolygon' else rabo
print('rabo',rabo.bounds)
import sys
m=A.scale(rabo,-1,1,origin=(0,0));m=A.translate(m,kx[2]-m.bounds[2]+2,0)
U2=unary_union([U,m])
zona=box(kx[0]+150,-120,kx[2]+20,60);U2=unary_union([U2,U2.intersection(zona).buffer(38).buffer(-38).intersection(zona)])
def svg(U,arq):
    a,b,c,d=U.bounds;p=20;parts=[]
    gs=U.geoms if hasattr(U,'geoms') else [U]
    for g in gs:
        for r in [g.exterior]+list(g.interiors):
            r=r.simplify(.6);parts.append('M'+'L'.join(f'{x-a+p:.1f} {d-y+p:.1f}' for x,y in list(r.coords)[:-1])+'Z')
    open(arq,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {c-a+2*p:.0f} {d-b+2*p:.0f}"><path fill="currentColor" fill-rule="evenodd" d="{"".join(parts)}"/></svg>')
svg(U2,'../site/assets/img/logo.svg');svg(U,'logo-a.svg')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1300,'height':800});g.set_content('<body style="margin:30px;background:#07080d;color:#eef0f5">'+open('logo-a.svg').read().replace('<svg','<svg width=900')+'<br>'+open('../site/assets/img/logo.svg').read().replace('<svg','<svg width=900'));g.screenshot(path='logo.png');b.close()
