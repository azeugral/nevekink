"""Nove artes do hero (1110x1500): desenhos dele sobre azul com retícula e peças na pele em preto e papel frio."""
import cv2,numpy as np,glob
from prep import S,w,rs,rec
W,H=1110,1500
PAPEL=np.array([0xf5,0xf0,0xee],np.float32);TINTA=np.array([0x0d,0x08,0x07],np.float32)
def fundo_azul(cx,cy):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);r=np.hypot((x-cx*W)/W,(y-cy*H)/H*1.2);t=np.clip(1-r/.95,0,1)
    c0=np.array([150,14,10],np.float32);c1=np.array([255,52,34],np.float32);b=c0+(c1-c0)*(t[...,None]**1.1)
    p=13.;a=np.pi/4;u=(x*np.cos(a)+y*np.sin(a))*np.pi/p;v=(-x*np.sin(a)+y*np.cos(a))*np.pi/p;q=(np.cos(u)*np.cos(v)+1)/2
    k=np.clip((q-(.30+t*.75))*7,0,1)[...,None];return b*(1-k)+np.array([70,8,9],np.float32)*k
def figura(img,maior=True):
    """recorta o desenho do fundo claro por inundação a partir da borda"""
    i=cv2.copyMakeBorder(img,6,6,6,6,0,value=(255,255,255));g=i.copy();h,l=g.shape[:2];m=np.zeros((h+2,l+2),np.uint8)
    for p in((0,0),(l-1,0),(0,h-1),(l-1,h-1)):
        if m[p[1]+1,p[0]+1]==0:cv2.floodFill(g,m,p,0,(7,)*3,(7,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE)
    a=(m[1:-1,1:-1]==0).astype(np.uint8)
    if maior:
        n,q,st,_=cv2.connectedComponentsWithStats(a);a=(q==1+np.argmax(st[1:,4])).astype(np.uint8)
    a=cv2.erode(a,np.ones((3,3)));ys,xs=np.nonzero(a);s=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1];return i[s],cv2.GaussianBlur(a[s].astype(np.float32),(0,0),1)
def monta(img,larg,cx,topo,azul=(.5,.38),flip=False):
    i,a=figura(img);s=larg*W/i.shape[1];i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else 3);a=cv2.resize(a,(i.shape[1],i.shape[0]))
    if flip:i=i[:,::-1];a=a[:,::-1]
    f=fundo_azul(*azul);x=int(cx*W-i.shape[1]/2);y=int(topo*H)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+i.shape[1]),min(H,y+i.shape[0]);ii=i[y0-y:y1-y,x0-x:x1-x].astype(np.float32);aa=a[y0-y:y1-y,x0-x:x1-x]
    A=np.zeros((H,W),np.float32);A[y0:y1,x0:x1]=aa
    # contorno de papel em volta da figura, como recorte de página
    c=cv2.GaussianBlur(cv2.dilate(A,cv2.getStructuringElement(2,(23,23))),(0,0),1.2)[...,None];f=f*(1-c)+PAPEL*c
    f[y0:y1,x0:x1]=f[y0:y1,x0:x1]*(1-aa[...,None])+ii*(PAPEL/255)*aa[...,None];return f.clip(0,255).astype(np.uint8)
def pele(i,cx,cy,l,g0=1.0):
    c=rec(i,cx,cy,l,W/H);c=rs(c,W,H);g=cv2.cvtColor(c,6);g=cv2.createCLAHE(2.0,(5,5)).apply(g).astype(np.float32)/255
    lo,hi=np.percentile(g,(1.5,93));g=np.clip((g-lo)/(hi-lo),0,1);g=g*g*(3-2*g);g=np.clip(g+(g-cv2.GaussianBlur(g,(0,0),2.5))*.8,0,1)**g0
    return (TINTA+(PAPEL-TINTA)*g[...,None]).astype(np.uint8)
I=lambda n:cv2.imread(glob.glob(f'ig/{n}*.jpg')[0])
o={}
v=cv2.imread('up/vegeta-dm.png');h,l=v.shape[:2];v=v[int(h*.075):int(h*.855),int(l*.075):int(l*.925)]
v=cv2.resize(v,(W,int(v.shape[0]*W/v.shape[1])),interpolation=3);c=np.full((H,W,3),255,np.uint8);z=1.12
v=cv2.resize(v,None,fx=z,fy=z,interpolation=3);x=(v.shape[1]-W)//2;v=v[60:,x:x+W][:H];c[:v.shape[0]]=v
o['c0']=(c.astype(np.float32)*PAPEL/255).astype(np.uint8)
o['e0']=monta(cv2.imread('destaques/disponivel_02.jpg'),0.90,.5,.07)
n=cv2.imread('destaques/disponivel_01.jpg').astype(np.float32);n=np.clip(n*(255/np.median(n[:200].reshape(-1,3),0)),0,255).astype(np.uint8)
o['d0']=monta(n,.86,.51,.09)
o['c1']=pele(I('009'),.485,.36,.62);o['e1']=pele(cv2.imread('up/nanami.png'),.52,.28,.80);o['d1']=pele(I('017'),.51,.40,.56)
def azulolho():
    c=rs(rec(I('017'),.51,.40,.56,W/H),W,H);h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);m=((h[...,0]>95)&(h[...,0]<115)&(h[...,1]>130)&(h[...,2]>70)).astype(np.uint8)
    n,q,st,_=cv2.connectedComponentsWithStats(m);m=(q==1+np.argmax(st[1:,4])).astype(np.float32);m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2)[...,None]
    g=o['d1'].astype(np.float32);return (g*(1-m)+(g*.45+np.array([255,52,34])*.75).clip(0,255)*m).astype(np.uint8)
o['d1']=azulolho()
o['c2']=pele(I('014'),.52,.36,.78)
bu=cv2.imread('destaques/flash_07.jpg');fr=cv2.imread('destaques/flash_06.jpg')
o['e2']=monta(bu[500:],.88,.5,.05);o['d2']=monta(fr[700:],.86,.5,.11)
for k,i in o.items():w('hero/'+k,i,88)
cv2.imwrite('h.jpg',np.vstack([np.hstack([cv2.resize(o[a+str(b)],(370,500),interpolation=3) for b in range(3) for a in 'ecd'])]))
