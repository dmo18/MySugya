"""Find the printed line segments on a scan of a Vilna page (Gemara, Rashi and Tosafot columns)."""
from collections import defaultdict

import cv2
import numpy as np
from collections import defaultdict
def load(p,scale=1):
    g=cv2.imread(p,0)
    if scale!=1: g=cv2.resize(g,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC)
    bg=cv2.medianBlur(cv2.resize(g,None,fx=.125,fy=.125),31); bg=cv2.resize(bg,g.shape[::-1])
    return cv2.divide(g,bg,scale=210)
def comps(n):
    b=(n<140).astype(np.uint8)
    k,l,s,c=cv2.connectedComponentsWithStats(b)
    return b,l,s
def words(s,gap=17):
    # letters: h 14..110
    idx=[i for i in range(1,len(s)) if 14<=s[i][3]<=120 and 5<=s[i][2]<=130 and s[i][4]>60]
    idx.sort(key=lambda i:s[i][0]); 
    par={i:i for i in idx}
    def f(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    grid=defaultdict(list)
    for i in idx:
        x,y,w,h,_=s[i]
        for r in range(y//40,(y+h)//40+1): grid[r].append(i)
    for r,L in grid.items():
        for a in range(len(L)):
            i=L[a];x,y,w,h,_=s[i]
            for j in L[a+1:]:
                X,Y,W,H,_=s[j]
                if X>x+w+gap: break
                ov=min(y+h,Y+H)-max(y,Y)
                if ov>.45*min(h,H): par[f(i)]=f(j)
    g=defaultdict(list)
    for i in idx:g[f(i)].append(i)
    out=[]
    for m in g.values():
        a=s[m]; x0=a[:,0].min();x1=(a[:,0]+a[:,2]).max();y0=a[:,1].min();y1=(a[:,1]+a[:,3]).max()
        big=a[a[:,2]>=15]; hh=np.median(big[:,3]) if len(big) else np.median(a[:,3])
        tops=np.median(big[:,1]) if len(big) else y0; 
        out.append(dict(x0=int(x0),x1=int(x1),y0=int(y0),y1=int(y1),h=float(hh),yc=float(tops+hh/2),m=m,n=len(m)))
    return out

def segs(W,k=1.0,edge_min=22):
    """Join words into printed line segments. k is the page scale relative to 3361 px wide scans.

    Returns the segments, the three gutters and the page block's left and right edge.
    """
    A=[w for w in W if (w['h']>=29*k or w['n']<=3) ]
    A.sort(key=lambda w:w['yc'])
    B=[w for w in A if w['h']>=31*k and w['n']>=2]
    def edge(v,rev):
        v=np.sort(np.array(v)); c=[(int(np.sum(abs(v-q)<=9)),q) for q in v]
        g=[q for n_,q in c if n_>=edge_min]; q=(max if rev else min)(g); return float(np.median(v[abs(v-q)<=14]))
    X0=edge([w['x0'] for w in B],0); X1=edge([w['x1'] for w in B],1)
    A=[w for w in A if w['x0']>X0-40*k and w['x1']<X1+40*k]
    order=sorted(range(len(A)),key=lambda i:-A[i]['x1'])
    cand={i:[] for i in order}
    for ii,i in enumerate(order):
        a=A[i]
        for j in order[ii+1:]:
            b=A[j]; gap=a['x0']-b['x1']
            if gap<-12 or gap>150: continue
            if abs(a['yc']-b['yc'])>14+(14 if min(a['n'],b['n'])<=2 or max(a['h'],b['h'])>55*k else 0): continue
            ov=min(a['y1'],b['y1'])-max(a['y0'],b['y0'])
            if ov<.4*min(a['y1']-a['y0'],b['y1']-b['y0']): continue
            cand[i].append((gap,j))
        cand[i].sort()
    TW=(X1-X0)/2326.
    gut=[]
    P=np.array([(A[c[0][1]]['x1'],A[i]['x0']) for i,c in cand.items() if c and c[0][0]>30])
    for p,q in ((605,690),(1138,1200),(1634,1719)):
        p=X0+p*TW;q=X0+q*TW
        m=(abs(P[:,0]-p)<=22*k)&(abs(P[:,1]-q)<=22*k)&(P[:,1]-P[:,0]>50*k)
        if m.sum()>=4: p,q=np.median(P[m,0]),np.median(P[m,1])
        gut.append((float(p),float(q),int(m.sum())))
    def ingut(w): 
        c=(w['x0']+w['x1'])/2
        return any(g[0]+4*k<c<g[1]-4*k and w['x1']-w['x0']<110*k for t,g in enumerate(gut) if t!=1)
    nxt={};taken=set()
    for i in order:
        if ingut(A[i]): continue
        for gap,j in cand[i]:
            if j in taken or ingut(A[j]): continue
            if any(abs(A[j]['x1']-g[0])<=15*k and A[i]['x0']>=g[1]-15*k for g in gut): break
            if any(abs(A[j]['x1']-g[0])<=15*k and abs(A[i]['x0']-g[1])<=15*k and A[i]['x0']-A[j]['x1']>50*k for g in gut): break
            nxt[i]=j;taken.add(j);break
    L=gut;Rr=(X0,X1)
    out=[]
    for i in range(len(A)):
        if i in taken or ingut(A[i]): continue
        c=[i]
        while c[-1] in nxt:c.append(nxt[c[-1]])
        ws=[A[q] for q in c]; n=sum(w['n'] for w in ws)
        bw=[w for w in ws if w['n']>=3 and w['h']<56*k] or ws
        out.append(dict(x0=min(w['x0'] for w in ws),x1=max(w['x1'] for w in ws),y0=min(w['y0'] for w in ws),y1=max(w['y1'] for w in ws),yc=float(np.median([w['yc'] for w in bw])),h=float(np.average([w['h'] for w in bw],weights=[w['n'] for w in bw])),n=n,ws=ws))
    return out,L,Rr


def crop(n,s,gut,X,k=1,H=48):
    """Straightened image of one line segment, H pixels tall."""
    x0,x1=s['x0'],s['x1']
    ys=[(w['yc'],(w['x0']+w['x1'])/2) for w in s['ws'] if w['n']>=2] or [(s['yc'],(x0+x1)/2)]
    xs=np.array([y[1] for y in ys]);yy=np.array([y[0] for y in ys])
    pol=np.polyfit(xs,yy,1) if len(xs)>=4 and np.ptp(xs)>300 else (0,np.median(yy))
    a=int(max(0,x0-14*k));b=int(x1+14*k); r=int(42*k)
    P=np.float32([[a,np.polyval(pol,a)-r],[b,np.polyval(pol,b)-r],[a,np.polyval(pol,a)+r]])
    W=int((b-a)*H/(2*r)); Q=np.float32([[0,0],[W,0],[0,H]])
    return cv2.warpAffine(n,cv2.getAffineTransform(P,Q),(W,H),flags=cv2.INTER_AREA,borderValue=210)

def cropw(n,xa,xb,y,sl,xm,H=40,r=42):
    a=int(max(0,xa-14));b=int(xb+14); f=lambda x:y+sl*(x-xm)
    P=np.float32([[a,f(a)-r],[b,f(b)-r],[a,f(a)+r]]);W=int((b-a)*H/(2*r))
    return cv2.warpAffine(n,cv2.getAffineTransform(P,np.float32([[0,0],[W,0],[0,H]])),(W,H),flags=cv2.INTER_AREA,borderValue=210)
