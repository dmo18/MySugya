"""Planted-error test: one letter is changed inside the scan, the text is not. Does the reader notice?"""
import random
from collections import Counter, defaultdict

import cv2
import numpy as np

from reader import dec, logits, ops, score, strip

def blobs(im):
    b=(im[4:36]<140).astype(np.uint8); n,l,s,c=cv2.connectedComponentsWithStats(b)
    iv=sorted((int(z[0]),int(z[0]+z[2])) for z in s[1:] if z[4]>=6 and z[1]<26 and z[1]+z[3]>8); m=[]
    for a,e in iv:
        if m and a<m[-1][1]-1: m[-1]=(m[-1][0],max(e,m[-1][1]))
        else: m.append((a,e))
    return m
CONF={'ד':'ר','ר':'ד','ה':'חת','ח':'הת','ו':'זי','י':'ו','ז':'ו','ב':'כ','כ':'ב','ג':'נ','נ':'ג','ס':'ם','ם':'ס','ן':'ו','ת':'חה','ט':'מ','מ':'ט','ץ':'ן','ע':'צ','צ':'ע','א':'ה','ש':'ע','ל':'ד','פ':'כ','ף':'ך','ק':'ה','ך':'ף'}
def letters(x):
    im=x['img'];W=im.shape[1]
    if '(' in x['t'] or '[' in x['t'] or '"' in x['t'] or "'" in x['t']: return {}
    B=[(a,e) for a,e in blobs(im) if (im[8:34,a:e]<140).sum()>=22 and (im[10:26,a:e]<140).any(1).sum()>=8]
    ls=[i for i,c in enumerate(x['t']) if 'א'<=c<='ת']
    if len(B)!=len(ls): return {}
    return {i:(max(a-1,0),min(e+1,W)) for i,(a,e) in zip(ls,B[::-1])}
def run(O,nets,fold_of,seed=5):
    rng=random.Random(seed)
    G=[(k,x) for k,x in O.items() if x and not ops(x['read'],x['t'])[0] and len(x['t'])>14]; rng.shuffle(G);G=G[:6000]
    LB=[letters(x) for k,x in G];pool=defaultdict(list)
    for (k,x),lb in zip(G,LB):
        for i,(a,e) in lb.items(): pool[k[0],k[2],x['t'][i]].append(x['img'][:,a:e])
    J=[]
    for (k,x),lb in zip(G,LB):
        if len(lb)<8: continue
        kind=rng.choice(['sub','sub','del','ins','dbl']);i=rng.choice(list(lb));a,e=lb[i];t=x['t'];im=x['img']
        if kind=='sub':
            c=rng.choice(CONF.get(t[i],'ה')); P=pool[k[0],k[2],c]
            if not P: continue
            g=rng.choice(P); new=np.hstack([im[:,:a],g,im[:,e:]]);t2=t[:i]+c+t[i+1:]
        elif kind=='del': new=np.hstack([im[:,:a],im[:,e:]]);t2=t[:i]+t[i+1:]
        else:
            c=rng.choice('ויהא') if kind=='ins' else rng.choice('וי')
            if kind=='dbl':
                L=[z for z in lb if t[z] in 'וי']
                if not L: continue
                i=rng.choice(L);a,e=lb[i];c=t[i]
            P=pool[k[0],k[2],c]
            if not P: continue
            g=rng.choice(P); new=np.hstack([im[:,:a],g,im[:,a:]]);t2=t[:i+1]+c+t[i+1:]
        J.append((k,kind,new,t,t2,fold_of(k)))
    C=defaultdict(Counter);miss=[]
    for f in (0,1):
        jj=[j for j in J if j[5]==f];L=logits(nets[f],[j[2] for j in jj])
        for j,l in zip(jj,L):
            r=dec(l);h=strip(r)!=strip(j[3]);
            if not h: 
                b2=score(l,j[3]); h2=any(c in 'יונלמבהאשת' and score(l,j[3][:i]+c+j[3][i:])-b2>-2 for i,c in enumerate(j[3]) if not(i and j[3][i-1]==c))
            else: h2=True
            C[j[1]]['planted']+=1;C[j[1]]['noticed']+=h2
            if not h2: miss.append((j[0],j[1],j[3],j[4]))
    return {k:dict(v) for k,v in sorted(C.items())},miss
