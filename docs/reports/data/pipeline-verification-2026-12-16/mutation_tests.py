"""Mutation tests run on 2026-12-16: each plants one defect in a scratch worktree
of the commit under test and runs the gate that should stop it. Run from any
directory with WT pointing at that worktree; it resets the worktree after each case."""
import json,re,subprocess,sys,os
WT='/tmp/wt'; Y=WT+'/modules/yoma'
def sh(c):
    r=subprocess.run(c,shell=True,cwd=WT,capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr)[-600:]
def reset():
    sh('git checkout -q -- . && git clean -qfd -e node_modules')
def seg_lines(ref):
    L=open(Y+'/source_store.js').read().split('\n')
    i=next(k for k,l in enumerate(L) if 'he: "וְאֵימָא עֲצֶרֶת' in l)+1
    return L,i
def m_he():
    L,i=seg_lines('Yoma.3a.5')
    j=next(k for k in range(i,i-8,-1) if re.search(r'\bhe: "',L[k]))
    L[j]=L[j].replace('ה','ח',1); open(Y+'/source_store.js','w').write('\n'.join(L))
def m_en():
    L,i=seg_lines('Yoma.3a.5')
    j=next(k for k in range(i,i-8,-1) if re.search(r'\ben: "',L[k]))
    L[j]=re.sub(r'\bnot\b','',L[j],1) if ' not ' in L[j] else L[j].replace(' the ',' a ',1); open(Y+'/source_store.js','w').write('\n'.join(L))
def m_vl():
    L,i=seg_lines('Yoma.3a.5')
    j=next(k for k in range(i,i-8,-1) if 'vilna_line:' in L[k])
    L[j]=re.sub(r'vilna_line: (\d+)',lambda m:f'vilna_line: {int(m.group(1))+1}',L[j],1); open(Y+'/source_store.js','w').write('\n'.join(L))
def lj(d): return Y+f'/assets/learning/yoma/{d}.learning.json'
def edit_json(d,fn):
    j=json.load(open(lj(d))); fn(j); json.dump(j,open(lj(d),'w'),ensure_ascii=False,indent=2); open(lj(d),'a').write('\n')
def m_writeup(): edit_json('6b',lambda j: j['sugyot'][0]['display'].__setitem__('oneLine',j['sugyot'][0]['display']['oneLine'].replace('tumah','purity',1)))
def m_rashilink(): edit_json('6b',lambda j: j['rashiTranslations'][3].__setitem__('linkedGemaraLineIds',[j['rashiTranslations'][-2]['linkedGemaraLineIds'][0]]))
def m_rashien(): edit_json('6b',lambda j: j['rashiTranslations'][3].__setitem__('en',j['rashiTranslations'][3]['en'].replace('impure','pure',1)))
def m_rashihe():
    p=Y+'/assets/talmuddev/3a.json'; s=open(p).read(); 
    d=json.loads(s); 
    k=[k for k in d if 'rashi' in k.lower()][0]; lines=d[k]
    x=lines[5]; 
    if isinstance(x,dict): f=[kk for kk in x if isinstance(x[kk],str) and re.search('[א-ת]',x[kk])][0]; x[f]=x[f].replace('ו','י',1)
    else: lines[5]=x.replace('ו','י',1)
    json.dump(d,open(p,'w'),ensure_ascii=False)
def m_range(): edit_json('8a',lambda j: j['sugyot'][0]['lineRange'].__setitem__('endVilnaLine',j['sugyot'][0]['lineRange']['endVilnaLine']+3))
def m_record_forge():
    p=WT+'/docs/reports/data/semantic-assurance/yoma/8a.json'; r=json.load(open(p)); r['reviews'][0]['seeds']['caught']=r['reviews'][0]['seeds']['planted']; r['openFindings']['S2']=0; 
    r['reviews'][0]['confirmed']['S3']=0; json.dump(r,open(p,'w'),ensure_ascii=False,indent=1)
def m_evidence_swap():
    e=WT+'/docs/reports/data/semantic-assurance/yoma/evidence/8a'; fs=sorted(x for x in os.listdir(e) if x.endswith('.findings.json'))
    a=json.load(open(f'{e}/{fs[-1]}')); a['findings']=[]; json.dump(a,open(f'{e}/{fs[-1]}','w'))
BUILD='npm run -s build:yoma >/dev/null 2>&1; '
M=[('Gemara Hebrew letter changed (3a)',m_he,BUILD+'npm run -s validate:source-exact:yoma'),
   ('Gemara English word changed (3a)',m_en,BUILD+'npm run -s validate:source-exact:yoma'),
   ('Printed line label off by one (3a)',m_vl,BUILD+'npm run -s validate:structure-exact:yoma'),
   ('Write-up word changed on measured page (6b)',m_writeup,BUILD+'python3 scripts/measured_cert.py validate --module yoma'),
   ('Rashi English polarity flip on measured page (6b)',m_rashien,BUILD+'python3 scripts/measured_cert.py validate --module yoma'),
   ('Rashi comment moved to page end (6b)',m_rashilink,BUILD+'npm run -s validate:rashi-lemma:yoma'),
   ('Rashi Hebrew letter changed in print list (3a)',m_rashihe,BUILD+'npm run -s validate:rashi-witness:yoma'),
   ('Topic line range widened by 3 (8a)',m_range,BUILD+'npm run -s validate:structure-exact:yoma && python3 scripts/measured_cert.py validate --module yoma'),
   ('Assurance record numbers forged (8a)',m_record_forge,'python3 scripts/measured_cert.py validate --module yoma'),
   ('Reviewer findings file emptied (8a)',m_evidence_swap,'python3 scripts/measured_cert.py validate --module yoma'),
]
only=sys.argv[1:]
for name,fn,cmd in M:
    if only and not any(o in name for o in only): continue
    reset()
    try: fn()
    except Exception as e: print('SETUP FAIL',name,e); continue
    diff=sh('git diff --stat | tail -1')[1].strip()
    rc,out=sh(cmd)
    print(f'{"CAUGHT" if rc!=0 else "MISSED"} rc={rc} | {name} | {diff}\n    {out.strip().splitlines()[-1] if out.strip() else ""}')
reset()
