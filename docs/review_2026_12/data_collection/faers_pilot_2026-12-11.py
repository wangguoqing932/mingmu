import json,sys,time,urllib.parse,urllib.request,csv,math
sys.path.insert(0,'src')
from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
BASE='https://api.fda.gov/drug/event.json'
def total(term):
    q={'search':term,'limit':1}
    for i in range(3):
        try:
            with urllib.request.urlopen(BASE+'?'+urllib.parse.urlencode(q),timeout=40) as r:
                return json.load(r)['meta']['results']['total']
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if i==2: raise
            time.sleep(2)
        except Exception:
            if i==2: raise
            time.sleep(2)
A={'bocai':'SPINACH','danggui':'DONG QUAI','danshen':'DANSHEN','dasuan':'GARLIC','gouqizi':'GOJI','hongcha':'BLACK TEA','jiang':'GINGER','jianghuang':'TURMERIC','kafei':'CAFFEINE','lvcha':'GREEN TEA','qincai':'CELERY','xigrapefruit':'GRAPEFRUIT','xihonghua':'SAFFRON','yangcong':'ONION','yinxingye':'GINKGO','yuyigalan':'KALE'}
B={'aspirin':'ASPIRIN','clonidine-eye':'CLONIDINE','dorzolamide':'DORZOLAMIDE','isosorbide':'ISOSORBIDE','mannitol':'MANNITOL','rivaroxaban':'RIVAROXABAN','tacrolimus':'TACROLIMUS','warfarin':'WARFARIN'}
rows=[json.loads(l) for l in open('data/datasets/extval-literature-cases/cases_inscope.jsonl',encoding='utf-8')]
N=total('_exists_:receivedate')
print('total reports',N)
out=[]
for r in rows:
    a=resolve_entity_a(r.get('entity_a') or ''); b=resolve_entity_b(r.get('entity_b') or '')
    fa=A.get(a.entity_a_id if a else ''); fb=B.get(b.entity_b_id if b else '')
    if not fa or not fb:
        out.append([r['case_id'],a.entity_a_id if a else '',b.entity_b_id if b else '','','','','','','not_mapped']); continue
    qa=f'patient.drug.medicinalproduct:"{fa}"'; qb=f'patient.drug.medicinalproduct:"{fb}"'
    ta=total(qa); tb=total(qb); tab=total(qa+' AND '+qb)
    a11=tab; b10=ta-tab; c01=tb-tab; d00=N-a11-b10-c01
    if a11>0 and b10>0 and c01>0:
        prr=(a11/(a11+b10))/(c01/(c01+d00)); ror=(a11*d00)/(b10*c01)
        chi=N*(a11*d00-b10*c01)**2/((a11+b10)*(c01+d00)*(a11+c01)*(b10+d00))
    else:
        prr=ror=chi=None
    out.append([r['case_id'],a.entity_a_id,b.entity_b_id,fa,fb,ta,tb,tab,
                f'{prr:.2f}' if prr else '',f'{ror:.2f}' if ror else '',f'{chi:.1f}' if chi else '',
                'signal' if (a11>=3 and prr and prr>=2 and chi and chi>=4) else ('no_signal' if a11 else 'no_reports')])
    print(r['case_id'],fa,fb,'a=',tab,'food=',ta,'drug=',tb,'PRR=',out[-1][8])
p='docs/review_2026_12/data_collection/faers_pilot_31_2026-12-11.csv'
with open(p,'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['case_id','food_id','drug_id','food_term','drug_term','food_total','drug_total','both','prr','ror','chi2','status']); w.writerows(out)
print('saved',p)
