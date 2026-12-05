# Build modelled element sets (TLEs) from published target orbits, used when live CelesTrak data is unavailable.
import json, math, datetime, re
MU=398600.4418; RE=6378.137
def cks(l): return str(sum(int(c) if c.isdigit() else (1 if c=='-' else 0) for c in l[:68])%10)
def gmst(t):
    jd=t.timestamp()/86400+2440587.5; T=(jd-2451545)/36525
    return math.radians((280.46061837+360.98564736629*(jd-2451545)+0.000387933*T*T)%360)
def tle(name,norad,intl,inc,raan,ecc,argp,ma,n,ep):
    yy=ep.year%100; doy=(ep-datetime.datetime(ep.year,1,1,tzinfo=datetime.timezone.utc)).total_seconds()/86400+1
    l1=f"1 {norad:05d}U {intl:<8s} {yy:02d}{doy:012.8f}  .00000000  00000-0  00000-0 0  999"; l1=l1[:68]+cks(l1)
    l2=f"2 {norad:05d} {inc%360:8.4f} {raan%360:8.4f} {int(round(ecc*1e7)):07d} {argp%360:8.4f} {ma%360:8.4f} {n:11.8f}    1"; l2=l2[:68]+cks(l2)
    assert len(l1)==69 and len(l2)==69,(l1,l2)
    return f"{name}\n{l1}\n{l2}\n"
def mm(hp,ha):
    a=RE+(hp+ha)/2; return 86400/(2*math.pi*math.sqrt(a**3/MU)), ((ha-hp)/2)/a
def plane(m,inc):
    """RAAN and argument of latitude at the pad, from launch time, site and launch azimuth."""
    t=datetime.datetime.fromisoformat(m['date'].replace('Z','+00:00'))
    phi=math.radians(m['site_lat']); lam=math.radians(m['site_lon']); i=math.radians(inc)
    su=max(-1,min(1,math.sin(phi)/math.sin(i))); u=math.asin(su)
    if math.cos(math.radians(m['az']))<0: u=math.pi-u      # southbound pass = descending
    dl=math.atan2(math.cos(i)*math.sin(u),math.cos(u))
    return t, math.degrees(gmst(t)+lam-dl), math.degrees(u)
# name, count, perigee km, apogee km, inc deg, argp deg (None = circular), geo longitude (deg E) for GEO
K=lambda n:[('AMAZON LEO',n,630,630,51.9,None,None)]   # Kuiper operational shell after orbit raising
SPEC={
 'VA263':[('CSO-3',1,800,800,98.6,None,None)],
 'VV26':[('BIOMASS',1,666,666,98.0,None,None)],
 'VV27':[('CO3D',4,502,502,97.4,None,None),('MICROCARB',1,650,650,98.0,None,None)],
 'VA264':[('METOP-SGA1',1,817,817,98.7,None,None)],
 'H3-F7':[('HTV-X1',1,415,420,51.6,None,None)],
 'VA265':[('SENTINEL-1D',1,693,693,98.2,None,None)],
 'VS3F2':[('VIASAT-3 F2',1,35786,35786,0.05,None,-79.0)],
 'VV28':[('KOMPSAT-7',1,576,576,97.7,None,None)],
 'VA266':[('GALILEO',2,23222,23222,56.0,None,None)],
 'VV29':[('SMILE',1,5027,120920,73.0,270.0,None)],
 'VA270':[('MTG-I2',1,35786,35786,0.8,None,9.5)],
 'VV30':[('SENTINEL-3C',1,814,814,98.6,None,None),('FLEX',1,814,814,98.6,None,None)],
}
d=json.load(open('data.json')); now=datetime.datetime(2026,12,4,tzinfo=datetime.timezone.utc); norad=90000
for m in d['missions']:
    m.pop('model',None)
    if m['status'] in ('PLANNED','FAILURE') or m.get('classified'): continue
    spec=SPEC.get(m['id'])
    if spec is None and 'Amazon Leo' in m['payload']:
        spec=K(int(re.match(r'(\d+)',m['payload']).group(1)))
    if not spec: continue
    intl=(m.get('intdes') or '').replace('-','')[2:] or '00000'
    out=''; letter=0
    for name,cnt,hp,ha,inc,argp,geo in spec:
        n,e=mm(hp,ha)
        for k in range(cnt):
            nm=f"{name} {k+1}" if cnt>1 else name; il=(intl+chr(65+letter%26))[:8]; letter+=1; norad+=1
            if geo is not None:
                ma=math.degrees(gmst(now))+geo; out+=tle(nm,norad,il,inc,0,0.0001,0,ma,1.00273791,now)
            else:
                t,raan,u=plane(m,inc)
                w=argp if argp is not None else 0.0
                ma=(u+25-w) + (360*k/cnt if cnt>1 else 0)   # ~25 deg downrange of the pad at injection, spread evenly
                out+=tle(nm,norad,il,inc,raan,max(e,0.0001),w,ma,n,t)
    m['model']=out
json.dump(d,open('data.json','w'),separators=(',',':'))
print(sum(1 for m in d['missions'] if m.get('model')),'missions modelled')
