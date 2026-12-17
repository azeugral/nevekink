# -*- coding: utf-8 -*-
"""Monta index.html a partir de tools/modelo.html e tools/dados.py."""
import json,sys,time
from html import escape as e
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from dados import *
S=Path(__file__).resolve().parent.parent
VZ='data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=='
img=lambda src,alt,w,h,cl='':f'<img {cl} src="{VZ}" data-src="{src}" alt="{e(alt)}" width="{w}" height="{h}" draggable="false">'
def filt(l,at):return ''.join(f'<button data-{at}="{a}" aria-pressed="{"true" if a=="todos" else "false"}">{e(b)}</button>' for a,b in l)
flash='';dados={}
for n,(i,t,u) in enumerate(F,1):
    c=f'NK{n:02d}';dados['f-'+i]={'t':t,'n':f'{c}, {dict(UNIV)[u]}','q':'Cada desenho é tatuado uma vez só.','s':f'assets/img/flash/{i}-g.webp','k':'flash','c':c,'u':u}
    flash+=f'<button class="fl" data-id="f-{i}" data-u="{u}" aria-label="{e(t)}, {c}, ver e reservar"><span class="cartao"><i></i>{img(f"assets/img/flash/{i}.webp","Flash "+t+", desenho do Nevekink",440,440)}</span><span class="nm"><b>{e(t)}</b><small>{c}</small></span></button>'
cards=''
for i,t,n,c,q in TRABALHOS:
    dados['t-'+i]={'t':t,'n':n,'q':q,'s':f'assets/img/g/{i}.webp','k':c}
    cards+=f'<button class="card" data-id="t-{i}" data-cat="{c}" aria-label="{e(t)}, ampliar"><span class="ft">{img(f"assets/img/p/{i}.webp",f"{t}, {n}",720,960)}</span></button>'
let=''.join(f'<button class="lt" data-l="{e(t)}" data-rv>{img(f"assets/img/letra/{i}.webp","Lettering "+t+" desenhado à mão",900,500)}</button>' for i,t in LETRAS)
arc=''.join(f'<article class="koma" data-rv><div class="ft">{img(f"assets/img/arco/{i}.webp",t,720,800)}<span class="nar">{m}</span></div><div class="tx"><h3>{e(t)}</h3><p>{e(q)}</p></div></article>' for i,m,t,q in ARCO)
reels=''.join(f'<div class="reel" data-rv><div class="ft"><video muted loop playsinline preload="auto" poster="assets/video/{n}.webp" data-src="assets/video/{n}.mp4" aria-label="{e(t)}"></video></div></div>' for n,t in(('trio','Goku, Togepi e Eevee recém-tatuados'),('maquina','Quebra-cabeça na máquina'),('jujutsu','Flashes de Jujutsu Kaisen na pele')))
faixa=''.join(f'<span>{t}</span><i></i>' for t in ['GEEK','LETTERING','FLASH','ANIME','BELO HORIZONTE']*8)
h=(S/'tools/modelo.html').read_text(encoding='utf8')
for k,v in {'FLASH':flash,'FFILT':filt(UNIV,'u'),'CARDS':cards,'FILTROS':filt(FILTROS,'f'),'LETRAS':let,'ARCO':arc,'REELS':reels,'FAIXA':faixa,'NF':str(len(F)),'JSON':json.dumps({'whats':WHATS,'ig':IG,'t':dados},ensure_ascii=False,separators=(',',':')),'V':str(int(time.time()))}.items():h=h.replace('{{'+k+'}}',v)
(S/'index.html').write_text(h,encoding='utf8');print(len(h)//1024,'KB')
