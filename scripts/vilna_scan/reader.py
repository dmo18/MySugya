"""Letter reader for Vilna type: a small convolutional CTC network, its decoder and its text aligner."""
import random
import re
import time

import numpy as np
import torch
import torch.nn as nn

AL=" 'אבגדהוזחטיךכלםמןנסעףפץצקרשת\"()[]"; IX={c:i+1 for i,c in enumerate(AL)}
def norm(t):
    t=t.replace('״','"').replace('׳',"'"); t=re.sub(r'[^א-ת\'"()\[\] ]',' ',t); t=re.sub(r'\s+',' ',t).strip()
    t=re.sub(r'([(\[]) ',r'\1',t); return re.sub(r' ([)\]])',r'\1',t)
class B(nn.Module):
    def __init__(s,a,b,st=1,k=(3,3)):
        super().__init__(); s.c=nn.Sequential(nn.Conv2d(a,b,k,padding=(k[0]//2,k[1]//2),bias=False),nn.BatchNorm2d(b),nn.ReLU())
    def forward(s,x): return s.c(x)
class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.f=nn.Sequential(B(1,24),nn.MaxPool2d(2),B(24,48),nn.MaxPool2d(2),B(48,80),B(80,80),nn.MaxPool2d((2,1)),B(80,112),nn.MaxPool2d((5,1)))
        s.g=nn.Sequential(nn.Dropout(.1),nn.Conv1d(112,160,5,padding=2),nn.BatchNorm1d(160),nn.ReLU(),nn.Conv1d(160,160,3,padding=1),nn.BatchNorm1d(160),nn.ReLU(),nn.Conv1d(160,len(AL)+1,1))
    def forward(s,x): return s.g(s.f(x).squeeze(2)).permute(2,0,1).log_softmax(2)
def prep(im): # flip so that reading order is left to right
    return (200-im[:,::-1].astype(np.float32))/100
def batches(items,bs,train):
    o=sorted(range(len(items)),key=lambda i:items[i][0].shape[1]+(random.random()*30 if train else 0))
    b=[o[i:i+bs] for i in range(0,len(o),bs)]
    if train: random.shuffle(b)
    for c in b:
        W=max(items[i][0].shape[1] for i in c); W=(W+7)//4*4
        x=np.zeros((len(c),1,40,W),np.float32)
        for r,i in enumerate(c):
            p=prep(items[i][0])
            if train:
                p=np.roll(p,random.randint(-2,2),0)*random.uniform(.8,1.2)+random.uniform(-.1,.1)
            x[r,0,:,:p.shape[1]]=p
        yield c,torch.from_numpy(x),torch.tensor([ (items[i][0].shape[1]+3)//4 for i in c])
def train(items,ep,net=None,lr=3e-3,log=''):
    net=net or Net(); ctc=nn.CTCLoss(zero_infinity=True); n=(len(items)+15)//16
    op=torch.optim.AdamW(net.parameters(),lr=lr,weight_decay=1e-3); sch=torch.optim.lr_scheduler.OneCycleLR(op,lr,total_steps=n*ep+1,pct_start=.15)
    for e in range(ep):
        net.train();t=time.time();L=0
        for c,x,xl in batches(items,16,True):
            ys=[[IX[z] for z in items[i][1]] for i in c]
            l=ctc(net(x),torch.tensor(sum(ys,[])),xl,torch.tensor([len(y) for y in ys]))
            op.zero_grad();l.backward();nn.utils.clip_grad_norm_(net.parameters(),2.);op.step();sch.step();L+=l.item()
        print(log,e,round(L/n,4),round(time.time()-t),'s',flush=True)
    return net
@torch.no_grad()
def logits(net,ims):
    net.eval();out=[None]*len(ims);it=[(i,) for i in ims]
    for c,x,xl in batches(it,32,False):
        o=net(x).permute(1,0,2).numpy()
        for r,i in enumerate(c): out[i]=o[r,:xl[r]]
    return out
def dec(o):
    a=o.argmax(1);s='';p=0
    for z in a:
        if z and z!=p:s+=AL[z-1]
        p=z
    return re.sub(' +',' ',s).strip()
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=[i+1]
        for j,y in enumerate(b): q.append(min(q[-1]+1,p[j+1]+1,p[j]+(x!=y)))
        p=q
    return p[-1]
def strip(t): return re.sub(r'[^א-ת]','',t)
def ali(v,reads):
    """align OCR reads of all segments to text lines, per column text, order by y. returns {(q,i):(seg,ed)}"""
    S=v['segs'];res={}
    R=[strip(r) for r in reads]
    for q,T in v['T'].items():
        T=[strip(norm(t)) for t in T]
        o=sorted(range(len(S)),key=lambda i:S[i]['yc'])
        for j,t in enumerate(T):
            if not t: continue
            c=[]
            for i in o:
                if abs(len(R[i])-len(t))>.6*len(t)+3: continue
                e=ed(R[i],t)/max(len(t),1)
                c.append((e,i))
            c.sort()
            res[q,j]=c[:4]
        # unique best with order constraint via DP
        m=len(T); cand=[(j,i,e) for j in range(m) for e,i in res.get((q,j),[]) if e<.62]
        cand.sort(key=lambda z:(z[0],S[z[1]]['yc'])); best=[]
        for a,(j,i,e) in enumerate(cand):
            b=(1.2-e,None)
            for p in range(a):
                J,I,_=cand[p]
                if J<j and I!=i and S[I]['yc']<S[i]['yc']-15 and best[p][0]+1.2-e>b[0]: b=(best[p][0]+1.2-e,p)
            best.append(b)
        for j in range(m): res[q,j]=None
        if best:
            a=max(range(len(best)),key=lambda z:best[z][0])
            while a is not None: res[q,cand[a][0]]=(cand[a][1],cand[a][2]);a=best[a][1]
    return {k:x for k,x in res.items()}
def score(o,t):
    """log P(t | image) under CTC"""
    y=torch.tensor([IX[c] for c in t]); x=torch.from_numpy(o)[:,None,:]
    return -nn.functional.ctc_loss(x,y[None],torch.tensor([len(o)]),torch.tensor([len(t)]),reduction='sum',zero_infinity=False).item()
from difflib import SequenceMatcher
def ops(read,t):
    a,b=strip(read),strip(t); return [(o,i,I,j,J) for o,i,I,j,J in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal'],a,b
