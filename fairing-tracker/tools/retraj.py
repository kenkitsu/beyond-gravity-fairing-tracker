import json, sys
from build import *
ids_skip={'KA-01','KA-02','KA-03','LA-04','LA-05','LA-06','LA-07','LA-08','VS3F2','USSF-106','USSF-87','LV-01'}
for f in ['res_a.json','res_b.json']:
    R=json.load(open(f))
    for k,r in R.items():
        if k in ids_skip: continue
        m=[x for x in M if x['id']==k][0]; p=r['params']; ev=m['ev']
        vv,_,_=build_vehicle(m)
        tr,st,q=simulate(vv,dict(kick=p[0],bias=p[1],T=p[2]),ev['end'],dt=0.5,events_extra=sorted(set(x for kk,x in ev.items() if kk!='end')),upper_target_alt=m.get('target_alt'),record_dt=4.0)
        r['traj']=[[a,round(b,4),round(c,4),round(d/1e3,2),round(e/1e3,3),round(g/1e3,3)] for a,b,c,d,e,g in tr]
        assert abs(st[ev['fair']]['h']/1e3-r['fair']['h'])<0.5, k
        print(k,'end alt',r['traj'][-1][3],'v',r['traj'][-1][4],'min alt>400',min(x[3] for x in r['traj'] if x[0]>400))
    json.dump(R,open(f,'w'))
