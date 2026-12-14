"""Recover all-bus weighted LMPs in a development case after proportional awards."""
from w3s2_grid import OUT,WEIGHT,Study,Day,model,optimize
import numpy as np
import json, csv
def prices(group,name,key):
    folder=OUT/group
    r=json.loads((folder/f"{name}__{key}.json").read_text())
    f=next(x for x in json.loads((folder/'fields.json').read_text()) if x['id']==key)
    s=Study([r['team']]+f['teams'])
    aa=np.concatenate(r["alphas"])
    allp=[]
    for i in range(5):
        with model("price") as m:
            d=Day(s,m,i,aa,alloc=False)
            optimize(m,[d])
            lmps=np.broadcast_to(d.bal.Pi[:,None],(24,len(s.z.ix))).copy()
            for row,t,line in d.rows:np.add.at(lmps,t,row.Pi[:,None]*s.z.h[line,:])
            allp.append(np.clip(lmps,0,5000))
    raw=np.vstack(allp)
    prices=WEIGHT@raw/WEIGHT.sum()
    return dict(zip(s.z.ix,prices)),raw
if __name__=='__main__':
    pr=[]
    for i in [0,1,2,6]:
        p,raw=prices("cap_pilot","lp_trim_1520",f"dev_{i:03}")
        pr.append(p)
    rows=[(b,np.mean([p[b] for p in pr]),*[p[b] for p in pr]) for b in pr[0]]
    rows.sort(key=lambda r:r[1])
    with (OUT/"cap_map.csv").open("w") as f:
        w=csv.writer(f)
        w.writerow(["bus","mean","d0","d1","d2","d6"])
        w.writerows(rows)
