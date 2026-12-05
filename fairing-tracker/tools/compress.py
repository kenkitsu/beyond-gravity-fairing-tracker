import json
d=json.load(open('data.json'))
def rnd(a):
    if isinstance(a,list) and a and isinstance(a[0],(int,float)) and len(a)<=8:
        return [round(a[0],1)]+[round(x,4) if i<2 else round(x,2) for i,x in enumerate(a[1:])]
    return a
for m in d['missions']:
    m['traj']=[rnd(p) for p in m['traj']]
    for h in m['halves']:h['path']=[rnd(p) for p in h['path']]
json.dump(d,open('data.json','w'),separators=(',',':'))
