# -*- coding: utf-8 -*-
"""Recorta os desenhos, um a um, sobre branco e sem a moldura do cartão. Saída: flash/<id>.png"""
import cv2,numpy as np,glob,os
D='destaques/';X=glob.glob('ig/001*_7.jpg')[0];Y=lambda n:glob.glob(f'ig/012*_{n}.jpg')[0]
C=[(D+'disponivel_05.jpg',{'jigglypuff':(14,24,128,140),'vulpix':(196,22,334,158),'gastly':(130,170,242,298),'squirtle':(25,280,147,454),'seadra':(172,316,334,460)}),
(D+'disponivel_06.jpg',{'cubone':(1,50,158,218),'magikarp':(174,42,328,184),'pikachu':(12,246,170,390),'psyduck':(188,290,334,440)}),
(D+'disponivel_07.jpg',{'vaporeon':(46,36,174,248),'charmander':(202,34,310,218),'mewtwo':(32,248,168,460),'butterfree':(180,258,324,394)}),
(D+'disponivel_08.jpg',{'mew':(28,36,152,192),'flareon':(176,28,344,190),'zapdos':(8,264,180,428),'jolteon':(176,244,342,420)}),
(D+'disponivel_09.jpg',{'ai':(32,78,152,208),'selo':(200,64,300,162),'barbabranca':(48,264,170,386),'ouroboros':(194,248,308,362)}),
(D+'disponivel_10.jpg',{'letral':(32,48,116,146),'simbolo':(222,40,322,134),'leque':(128,166,212,272),'cruz':(31,296,136,422),'espiral':(240,264,310,426)}),
(D+'disponivel_11.jpg',{'pilula':(50,42,126,194),'trevo':(220,68,300,170),'coracao':(56,226,256,428)}),
(D+'flash_11.jpg',{'olho1':(22,2,178,116),'olho2':(168,100,330,216),'olho3':(12,196,168,306),'olho4':(116,296,326,422)}),
(D+'flash_12.jpg',{'nuvem1':(16,-14,200,116),'nuvem2':(184,92,330,194),'nuvem3':(20,172,174,278),'nuvem4':(14,294,172,404),'nuvem5':(182,280,336,388)}),
(X,{'goomba':(190,38,308,164),'planta':(42,48,152,170),'spiny':(38,248,180,380),'thwomp':(204,222,312,356)}),
(Y(1),{'buu':(190,24,310,192),'vegeta':(186,262,312,436),'freeza':(28,272,156,438)}),
(Y(2),{'nanami':(22,30,184,236),'orochimaru':(144,174,324,436)}),
(Y(3),{'gyarados':(22,24,200,266),'lucario':(178,138,304,432)}),
(Y(5),{'luffy':(26,28,164,148),'caveira':(32,214,150,392),'tanjiro':(186,218,308,400)})]
os.makedirs('flash',exist_ok=True)
def grava(n,i,T=1000,mg=.06):
    h,w=i.shape[:2];s=(T*(1-2*mg))/max(h,w);j=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    c=np.full((T,T,3),255,np.uint8);y=(T-j.shape[0])//2;x=(T-j.shape[1])//2;c[y:y+j.shape[0],x:x+j.shape[1]]=j;cv2.imwrite(f'flash/{n}.png',c)
def main():
    for f,P in C:
        i=cv2.imread(f);h,w=i.shape[:2];e=w/360;oy=int(h*.1) if h>2000 else 0
        g=i.min(2)if False else cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)
        m=((g<246)|(cv2.cvtColor(i,cv2.COLOR_BGR2HSV)[...,1]>40)).astype(np.uint8)
        # fio vertical da moldura: traço com no máximo 9 px de largura nas faixas laterais
        esc=((g<200)).astype(np.uint8);larg=cv2.morphologyEx(esc,cv2.MORPH_OPEN,np.ones((1,int(3.2*e)),np.uint8))
        alt=cv2.morphologyEx(esc,cv2.MORPH_OPEN,np.ones((int(22*e),1),np.uint8))
        fio=((alt>0)&(larg==0)).astype(np.uint8)
        col=fio.sum(0);cols=[x for x in range(w) if col[x]>h*.12 and (x<w*.16 or x>w*.84)]
        lim=np.zeros_like(m)
        for x in cols: lim[:,max(0,x-3):x+4]=1
        tira=(lim>0)&(larg==0)
        m[tira]=0;i=i.copy();i[tira]=255
        n,l,st,c=cv2.connectedComponentsWithStats(m,connectivity=8)
        for nome,(a,b,cc,d) in P.items():
            x0,y0,x1,y1=[int(v) for v in (a*e,b*e+oy,cc*e,d*e+oy)];x0=max(0,x0);x1=min(w,x1);y0=max(0,y0)
            q=np.bincount(l[y0:y1,x0:x1].ravel(),minlength=n);ok=(q>st[:,4]*.8)&(st[:,4]>12*e);ok[0]=False
            # pontinhos da moldura: pequenos, colados nas laterais
            for k in np.nonzero(ok)[0]:
                cx=c[k][0]/w
                if st[k,4]<700*e*e/4 and (cx<.075 or cx>.925): ok[k]=False
                if st[k,4]<40*e*e/4 and nome in('olho4','orochimaru','vegeta','buu'): ok[k]=False
            mk=ok[l];ys,xs=np.nonzero(mk)
            if not len(ys): print('VAZIO',nome);continue
            mk=cv2.dilate(mk.astype(np.uint8),np.ones((3,3),np.uint8))>0
            r=np.where(mk[...,None],i,255).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1]
            print(nome,r.shape[1],r.shape[0],end=' | ');grava(nome,r)
    # avulsos
    v=cv2.imread(Y(1));z=v[int(26*4):int(184*4),int(16*4):int(178*4)].copy();g=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY)
    mi=np.zeros(g.shape,np.uint8);mi[:,:70]=(g[:,:70]<190)*255;mi[:16]=255*(g[:16]<235);mi=cv2.dilate(mi,np.ones((9,9),np.uint8));z=cv2.inpaint(z,mi,5,cv2.INPAINT_TELEA);grava('raditz',z,mg=.02)
    v=cv2.imread('up/vegeta-dm.png' if os.path.exists('up/vegeta-dm.png') else 'nevekink-vegeta-dm.jpg');H,W=v.shape[:2]
    grava('vegeta-ki',v[int(H*.07):int(H*.875),int(W*.075):int(W*.925)],mg=.02)
    v=cv2.imread(D+'disponivel_02.jpg');s=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY)<240;ys,xs=np.nonzero(s);grava('luffy-chapeu',v[ys.min():ys.max(),xs.min():xs.max()])
    v=cv2.imread(D+'disponivel_01.jpg').astype(np.float32);v=np.clip(v*(255/np.median(v[:200].reshape(-1,3),0)),0,255).astype(np.uint8)
    s=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY)<225;s=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)));ys,xs=np.nonzero(s);grava('nanami-perfil',v[ys.min():ys.max(),xs.min():xs.max()])
    fs=sorted(glob.glob('flash/*.png'));L=[]
    for f in fs:
        t=cv2.resize(cv2.imread(f),(230,230),interpolation=cv2.INTER_AREA);cv2.rectangle(t,(0,0),(229,229),(200,90,0),1);cv2.putText(t,os.path.basename(f)[:-4],(4,14),0,.45,(0,0,255),1);L.append(t)
    while len(L)%10:L.append(L[0]*0)
    cv2.imwrite('flash.jpg',np.vstack([np.hstack(L[j:j+10]) for j in range(0,len(L),10)]));print(len(fs))
if __name__=='__main__':main()
