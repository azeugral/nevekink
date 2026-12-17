# -*- coding: utf-8 -*-
"""Gera as imagens do site a partir de _ref: grade, flashes, letterings, decalque x pronta, retrato, arco."""
import cv2,numpy as np,glob,os
S='../site/assets/img/'
for d in('p','g','flash','letra','deca','arco','hero'):os.makedirs(S+d,exist_ok=True)
I=lambda n:cv2.imread(glob.glob(f'ig/{n}*.jpg')[0] if not n.startswith('up/') else n)
def w(p,i,q=86):cv2.imwrite(S+p+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
def rs(i,W,H=None):
    H=H or round(i.shape[0]*W/i.shape[1]);return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA if W<i.shape[1] else cv2.INTER_LANCZOS4)
def rec(i,cx,cy,lg,ar=.75):
    h,W=i.shape[:2];a=lg*W;b=a/ar
    if b>h:b=h;a=b*ar
    x=min(max(0,cx*W-a/2),W-a);y=min(max(0,cy*h-b/2),h-b);return i[int(y):int(y+b),int(x):int(x+a)]
# id: fonte, centro x, centro y, largura
P={'grito':('009',.5,.5,.94),'nanami':('up/nanami.png',.52,.46,1),'trio':('up/trio.png',.5,.60,.95),'fucklove':('008_DRvCmVKDrBx_1',.5,.47,.86),
'urso':('up/urso.png',.5,.46,.95),'lovebitch':('005',.5,.5,1),'olhoazul':('017',.5,.46,.9),'boca':('up/boca.png',.36,.42,.72),
'quebra':('011_DQzBJvBjv52_1',.5,.47,.80),'marvin':('006',.46,.5,1),'dedo':('up/dedo.png',.52,.55,.80),'trunks':('014',.5,.5,1),
'luffy':('015',.5,.48,.86),'itachi':('013',.5,.5,1),'pokemon':('010',.5,.5,.99),'letras':('016',.48,.45,.98)}
def grade():
    for k,(n,cx,cy,l) in P.items():
        i=I(n);w('p/'+k,rs(rec(i,cx,cy,l),720,960));g=i if i.shape[1]<=1600 else rs(i,1440)
        w('g/'+k,g,84)
def flashes():
    for f in glob.glob('flash/*.png'):w('flash/'+os.path.basename(f)[:-4],rs(cv2.imread(f),560),84)
L={'babygirl':(75,265,510,450),'ambition':(515,5,865,180),'family':(590,190,930,360),'disciplina':(655,395,970,605),'fearless':(640,755,1085,1015),'destiny':(655,1165,1090,1385)}
def letras():
    i=I('016').astype(np.float32);e=i.shape[1]/1100
    for k,(a,b,c,d) in L.items():
        z=i[int(b*e):int(d*e),int(a*e):int(c*e)];z=cv2.resize(z,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        g=z.min(2) if k in('destiny',) else cv2.cvtColor(z.clip(0,255).astype(np.uint8),6).astype(np.float32)
        if k in('babygirl','ambition'):g=z[...,2]
        if k=='destiny':g=z[...,1]
        fd=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(91,91))),(0,0),24);r=g/np.maximum(fd,1)
        lo,hi={'family':(.70,.86),'disciplina':(.66,.86)}.get(k,(.55,.82));al=np.clip((hi-r)/(hi-lo),0,1);al=cv2.GaussianBlur(al,(0,0),1.1);al=np.clip((al-.3)/.4,0,1)
        n,l,st,_=cv2.connectedComponentsWithStats((al>.4).astype(np.uint8));ok=st[:,4]>400;ok[0]=False
        # fora as sombras da borda da folha
        H,W=al.shape
        for q in range(1,n):
            x,y,aa,bb,ar=st[q]
            if ar<9000 and (x<4 or y<4 or x+aa>W-4 or y+bb>H-4):ok[q]=False
        al*=cv2.dilate(ok[l].astype(np.uint8),np.ones((5,5)));ys,xs=np.nonzero(al>.3);al=al[ys.min():ys.max()+1,xs.min():xs.max()+1]
        o=np.dstack([np.full(al.shape,245,np.uint8),np.full(al.shape,240,np.uint8),np.full(al.shape,238,np.uint8),(al*255).astype(np.uint8)])
        o=cv2.copyMakeBorder(o,12,12,12,12,0);s=900/o.shape[1];o=cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);w('letra/'+k,o,90)
def retrato():
    i=I('007');c=rec(i,.56,.5,.96,.82);c=rs(c,1400);g=cv2.cvtColor(c,6).astype(np.float32)/255
    g=cv2.createCLAHE(2.2,(6,6)).apply((g*255).astype(np.uint8)).astype(np.float32)/255;g=np.clip((g-.10)/.78,0,1)
    g=np.clip(g+(g-cv2.GaussianBlur(g,(0,0),3))*1.1,0,1)
    H,W=g.shape;y,x=np.mgrid[0:H,0:W].astype(np.float32);p=9.;a=np.pi/4
    u=(x*np.cos(a)+y*np.sin(a))*np.pi/p;v=(-x*np.sin(a)+y*np.cos(a))*np.pi/p;t=(np.cos(u)*np.cos(v)+1)/2
    meio=np.clip((g-(t*.62+.16))*5+.5,0,1);b=cv2.GaussianBlur(g,(0,0),1);o=np.where(b<.2,b*.6,np.where(b>.8,1,meio));o=.75*o+.25*g
    A=np.array([0x0d,0x08,0x07]);B=np.array([0xf5,0xf0,0xee]);o=(A+(B-A)*o[...,None]).clip(0,255).astype(np.uint8);w('retrato',o,82)
def arco():
    for k,(n,cx,cy,l) in {'a1':('017',.5,.42,.72),'a2':('014',.5,.36,.82),'a3':('007',.5,.5,1),'a4':('011_DQzBJvBjv52_1',.5,.47,.62),'a5':('016',.3,.42,.6),'a6':('009',.5,.34,.75),'a7':('up/nanami.png',.52,.26,.9)}.items():
        c=rs(rec(I(n),cx,cy,l,.9),720,800);g=cv2.cvtColor(c,6).astype(np.float32)/255;lo,hi=np.percentile(g,(1,97));g=np.clip((g-lo)/(hi-lo),0,1)**1.05
        A=np.array([0x0d,0x08,0x07]);B=np.array([0xf5,0xf0,0xee]);w('arco/'+k,(A+(B-A)*g[...,None]).astype(np.uint8),84)
    f=np.full((800,720,3),255,np.uint8);v=cv2.imread('flash/vegeta-ki.png')
    v=rs(v,860);f=v[30:830,70:790];w('arco/a8',f,86)
if __name__=='__main__':
    grade();flashes();letras();retrato();arco()
    def folha(fs,W,H,C,bg=60):
        o=[]
        for f in fs:
            i=cv2.imread(f,cv2.IMREAD_UNCHANGED)
            if i.shape[2]==4:al=i[...,3:]/255.;i=(i[...,:3]*al+np.array([200,20,20])*(1-al)).astype(np.uint8)
            s=min(W/i.shape[1],H/i.shape[0]);j=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);t=np.full((H,W,3),bg,np.uint8);t[:j.shape[0],:j.shape[1]]=j;o.append(t)
        while len(o)%C:o.append(o[0]*0)
        return np.vstack([np.hstack(o[k:k+C]) for k in range(0,len(o),C)])
    cv2.imwrite('p1.jpg',folha([S+f'p/{k}.webp' for k in P],250,334,8));cv2.imwrite('p2.jpg',folha([S+f'letra/{k}.webp' for k in L],660,360,3))
    cv2.imwrite('p3.jpg',folha([S+'retrato.webp']+[S+f'arco/a{k}.webp' for k in range(1,9)],400,490,5))
