"""Alinha a foto do decalque com a da tattoo pronta (mesmo enquadramento) para o comparador."""
import cv2,numpy as np,glob
from prep import S,w,rs,rec
def maior(m,box=None):
    if box is not None:
        z=np.zeros_like(m);x0,y0,x1,y1=box;H,W=m.shape;z[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=1;m=m*z
    return m
def bbox(m):
    ys,xs=np.nonzero(m);return np.percentile(xs,.5),np.percentile(ys,.5),np.percentile(xs,99.5),np.percentile(ys,99.5)
V=[]
for nome,a,b,ba,bb,(cx,cy,l) in (('fucklove','008_DRvCmVKDrBx_3','008_DRvCmVKDrBx_1',(.2,.24,.70,.72),(.30,.22,.74,.64),(.5,.44,.72)),('quebra','011_DQzBJvBjv52_3','011_DQzBJvBjv52_1',(.2,.15,.76,.70),(.28,.23,.71,.72),(.5,.47,.72))):
    A=cv2.imread(glob.glob(f'ig/{a}*.jpg')[0]);B=cv2.imread(glob.glob(f'ig/{b}*.jpg')[0])
    a0=A.astype(np.float32);rx=(a0[...,0]+a0[...,2])/2-a0[...,1]
    base=cv2.GaussianBlur(rx,(0,0),25);ma=maior(((rx-base)>9).astype(np.uint8),ba)
    g=cv2.cvtColor(B,6).astype(np.float32);f=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((61,61))),(0,0),20);mb=maior((g/f<.58).astype(np.uint8),bb)
    for m in(ma,mb):
        n,q,st,_=cv2.connectedComponentsWithStats(m)
        for k in range(1,n):
            if st[k,4]<80:m[q==k]=0
    xa=bbox(ma);xb=bbox(mb);print(nome,[int(v) for v in xa],[int(v) for v in xb])
    sx=(xb[2]-xb[0])/(xa[2]-xa[0]);sy=(xb[3]-xb[1])/(xa[3]-xa[1])
    M=np.array([[sx,0,xb[0]-sx*xa[0]],[0,sy,xb[1]-sy*xa[1]],[0,0,1]],np.float32)
    inv=np.linalg.inv(M).astype(np.float32);e=.5;E=np.diag([e,e,1]).astype(np.float32)
    inv=E@inv@np.linalg.inv(E);best=None
    TA=cv2.resize(ma.astype(np.float32),None,fx=e,fy=e,interpolation=3);TB=cv2.resize(mb.astype(np.float32),None,fx=e,fy=e,interpolation=3)
    W=inv.astype(np.float32);W/=W[2,2]
    for sig,modo in((18,2),(9,2),(5,3),(2.5,3),(1.5,3)):
        ta=cv2.GaussianBlur(TA,(0,0),sig);tb=cv2.GaussianBlur(TB,(0,0),sig)
        try:
            if modo==2:
                c,w2=cv2.findTransformECC(tb,ta,W[:2].copy(),cv2.MOTION_AFFINE,(3,300,1e-7),None,1);W=np.vstack([w2,[0,0,1]]).astype(np.float32)
            else:c,W=cv2.findTransformECC(tb,ta,W.copy(),cv2.MOTION_HOMOGRAPHY,(3,300,1e-7),None,1)
            print(sig,round(c,3))
        except cv2.error as x:print('ecc falhou',sig)
    Wf=np.linalg.inv(E)@W@E
    al=cv2.warpPerspective(A,Wf,(B.shape[1],B.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
    cob=cv2.warpPerspective(np.full(A.shape[:2],255,np.uint8),Wf,(B.shape[1],B.shape[0]),flags=cv2.WARP_INVERSE_MAP)
    ca=rec(al,cx,cy,l,.8);cb=rec(B,cx,cy,l,.8);print('cobertura',rec(cob,cx,cy,l,.8).mean()/255)
    ca=rs(ca,1120,1400);cb=rs(cb,1120,1400);w('deca/'+nome+'-decalque',ca,86);w('deca/'+nome+'-pronta',cb,86)
    V+=[ca,cb,cv2.addWeighted(ca,.5,cb,.5,0)]
cv2.imwrite('d.jpg',cv2.resize(np.hstack(V),None,fx=.3,fy=.3,interpolation=3))
