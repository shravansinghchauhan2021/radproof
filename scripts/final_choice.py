"""The locked draft choice (results/frozen_round2.json) applied to the test drafts. Reads no test radiologist report.
Usage: python scripts/final_choice.py 0.3 0.1 '{"effusion":0,"atelectasis":0.25,"other":0.5}' "trained + detector, locked rule"
"""
import json,sys,re
import numpy as np
sys.path.insert(0,'src')
from radproof.choose import library, KEYS
from radproof.consensus import clean, overlap
from radproof.findings import present
from radproof.mistakes import FINDINGS
from radproof.detector import KEYS as DK
a,b=map(float,sys.argv[1:3]); SH=json.loads(sys.argv[3]); name=sys.argv[4]
R=lambda f:json.load(open(f,encoding='utf-8'))
facts=R('results/facts/facts.json'); facts.update(R('results/facts_drafts/facts.json')); facts.update(R('results/facts_test/facts_test_drafts.json')); lib=library(facts)
ids=[x['id'] for x in R('data/split.json')['test']]
z=np.load('results/detector/scores_test.npz'); shift=np.array([SH.get(k,SH['other']) for k in DK])
said={i:{k for k,v in zip(DK,row) if v} for i,row in zip(ids,z['new']>=z['cut']+shift)}
D={n:{x['id']:x['drafts'] for x in R(f'results/test2/{n}.json')} for n in ('test_e1','test_e2')}
NORM={'normal','clear','unremarkable','intact','limits','stable','expanded','inflated','size','within','well','appropriate','aerated','grossly','free','midline','satisfactory','contour','contours','silhouette'}
CHECK=[r'\blungs?\b',r'\bheart\b|\bcardiac\b|cardiomediastinal',r'mediastin',r'effusion',r'pneumothora',r'osseous|\bbon[ye]s?\b|\bbony\b|skelet']
def extras(t,hint):
    hw=set()
    for k in hint: hw|=set(re.findall(r'[a-z]+',FINDINGS[k].lower()))
    return len({x[0].lower() for x in facts[clean(t)] if x[1]=='Observation::definitely present' and x[0].lower() not in NORM and x[0].lower() not in hw})
def cover(t): return sum(bool(re.search(c,t,re.I)) for c in CHECK)/len(CHECK)
def choose(i):
    ds=D['test_e1'][i]+D['test_e2'][i]; T=[clean(t) for t in ds]; h=said[i]
    keep=[j for j in range(len(T)) if present(T[j])&KEYS==h] or list(range(len(T)))
    V=[facts[t] for t in T]+lib.get(frozenset(h),[])
    def sc(j):
        o=[overlap(facts[T[j]],v) for k,v in enumerate(V) if k!=j]
        return np.mean(o)+a*cover(ds[j])-b*extras(ds[j],h)
    return ds[max(keep,key=sc)]
assert set(said)==set(ids)==set(D['test_e1'])
orig={x['id']:x['written'] for x in R('results/test/test_untuned.json')}
S={'part':'test','systems':{'original model, plain prompt':orig, name:{i:choose(i) for i in ids}}}
json.dump(S,open('data/kaggle_split/systems.json','w',encoding='utf-8'))
json.dump({'part':'test','limit':0,'systems':list(S['systems'])},open('data/kaggle_split/green_systems.json','w',encoding='utf-8'))
print('wrote',{k:len(v) for k,v in S['systems'].items()})
