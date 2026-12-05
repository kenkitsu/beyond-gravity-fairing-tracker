"""Merge model results with mission metadata -> data.json for the tracker page."""
import json, math
from missions import M, SITES
from sim import gc_dist, bearing

R = {}
for f in ['res_a.json', 'res_b.json', 'res_c.json', 'res_d.json', 'res_e.json', 'res_f.json']:
    try:
        R.update(json.load(open(f)))
    except Exception:
        pass

PLACES = [('Kourou', 5.16, -52.65), ('Barbados', 13.10, -59.61), ('Tobago', 11.25, -60.67), ('Martinique', 14.64, -61.02),
          ('Guadeloupe', 16.25, -61.55), ('Antigua', 17.07, -61.80), ('Puerto Rico', 18.22, -66.59), ('Bermuda', 32.31, -64.78),
          ('Cape Hatteras', 35.25, -75.53), ('Cape Canaveral', 28.39, -80.60), ('Nassau, Bahamas', 25.05, -77.35),
          ('Turks & Caicos', 21.69, -71.80), ('Cayenne', 4.94, -52.33), ('Paramaribo', 5.85, -55.20),
          ('Tanegashima', 30.55, 130.97), ('Chichijima', 27.09, 142.19), ('Minami-Daito', 25.83, 131.23),
          ('Fortaleza', -3.73, -38.52), ('Cape Verde (Sal)', 16.74, -22.94), ('Azores (Ponta Delgada)', 37.74, -25.67),
          ('Halifax', 44.65, -63.57), ('Nantucket', 41.28, -70.10)]
DIRS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']


def region(lat, lon):
    if 100 < lon < 180:
        ocean = 'Philippine Sea / NW Pacific'
    elif lat >= 0:
        ocean = 'North Atlantic Ocean'
    else:
        ocean = 'South Atlantic Ocean'
    best = min(PLACES, key=lambda p: gc_dist(lat, lon, p[1], p[2]))
    d = gc_dist(best[1], best[2], lat, lon)
    b = bearing(best[1], best[2], lat, lon)
    return ocean, f"~{round(d / 10) * 10:,} km {DIRS[int((b + 11.25) // 22.5) % 16]} of {best[0]}"


FAM = {'A62': ('Ariane 6', 'Ariane 62'), 'A64': ('Ariane 6', 'Ariane 64'), 'VEGAC': ('Vega C', 'Vega C'),
       'AV551': ('Atlas V', 'Atlas V 551'), 'VC4S': ('Vulcan', 'Vulcan VC4S'), 'VC6L': ('Vulcan', 'Vulcan VC6L'),
       'H3_24W': ('H3', 'H3-24W')}
FAIR_LABEL = {'short': 'short', 'long': 'long', 'medium': 'medium', 'standard': 'standard'}
EVNAME = dict(boost_sep='Booster (ESR) separation', fair='Fairing jettison', ms_sep='Main stage separation',
              ue_ign='Upper stage (Vinci) ignition', s1_sep='P120C stage 1 separation', s2_sep='Zefiro 40 separation',
              s3_sep='Zefiro 9 separation', srb_sep='Solid rocket booster jettison', beco='Booster engine cutoff (BECO)',
              sep='Stage separation', mes='Centaur ignition (MES-1)', meco='1st stage cutoff (MECO)', ign2='2nd stage ignition',
              fail='Anomaly declared (~T+10 min)')

INTDES = {'VA263':'2025-044','VA264':'2025-172','VA265':'2025-251','VA266':'2025-302','VA267':'2026-030','VA268':'2026-098',
  'VA269':'2026-140','VV26':'2025-090','VV27':'2025-156','VV28':'2025-279','VV29':'2026-109','VV30':'2026-209',
  'KA-01':'2025-088','KA-02':'2025-134','KA-03':'2025-217','LA-04':'2025-301','LA-05':'2026-072','LA-06':'2026-095','LA-07':'2026-118','LA-08':'2026-151',
  'VS3F2':'2025-261','USSF-106':'2025-173','USSF-87':'2026-029','H3-F7':'2025-241','VA270':'2026-198'}
NAMEHINT = {'VA270':'MTG','VA271':'KUIPER'}
CLASSIFIED = {'USSF-106','USSF-87'}
def oclass(m):
    i=m['id']
    if 'Leo' in m['name'] or 'Kuiper' in m['name']: return 'LEO constellation'
    if i in ('VA266',): return 'MEO'
    if i in ('VA270','VS3F2','USSF-106','USSF-87'): return 'GTO / GSO'
    if i=='H3-F7': return 'ISS'
    return 'SSO / polar'
CUSTOMER = {'VA263':'CNES / DGA','VA264':'EUMETSAT / ESA','VA265':'ESA / EU Copernicus','VA266':'EU / ESA','VA270':'EUMETSAT / ESA','VA272':'EUMETSAT / ESA',
  'VV26':'ESA','VV27':'CNES / Airbus','VV28':'KARI','VV29':'ESA / CAS','VV30':'ESA / EU Copernicus','VV31':'ASI',
  'VS3F2':'Viasat','USSF-106':'US Space Force','USSF-87':'US Space Force','H3-F7':'JAXA'}
out = []
for m in M:
    r = R.get(m['id'])
    if not r:
        continue
    fam, cfg = FAM[m['veh']]
    s = SITES[m['site']]
    oc, near = region(r['splash']['lat'], r['splash']['lon'])
    for h in r['halves']:
        h['ocean'], h['near'] = region(h['lat'], h['lon'])
    evs = sorted([dict(key=k, name=EVNAME.get(k, k), **v) for k, v in r['events'].items()], key=lambda e: e['t'])
    fl = m.get('fairing')
    fdesc = {'A62': f"Beyond Gravity 5.4 m {'14 m short' if fl=='short' else '20 m long'} (CFRP, Emmen)",
             'A64': f"Beyond Gravity 5.4 m {'14 m short' if fl=='short' else '20 m long'} (CFRP, Emmen)",
             'VEGAC': 'Beyond Gravity 3.3 m Vega C fairing (Emmen)',
             'AV551': f"Beyond Gravity 5.4 m {fl} Atlas 5-m fairing (Decatur)",
             'VC4S': f"Beyond Gravity 5.4 m {'15.5 m standard' if fl=='standard' else '21.3 m long'} (Decatur)",
             'VC6L': f"Beyond Gravity 5.4 m {'15.5 m standard' if fl=='standard' else '21.3 m long'} (Decatur)",
             'H3_24W': 'Beyond Gravity 5.4 m W-type (HTV-X) fairing'}[m['veh']]
    out.append(dict(
        id=m['id'], date=m['date'], year=int(m['date'][:4]), family=fam, config=cfg, name=m['name'], payload=m['payload'],
        pay_kg=m['pay_kg'], orbit=m['orbit'], inc=m['inc'], site=s['name'], site_lat=s['lat'], site_lon=s['lon'],
        status=m['status'], anomaly=m.get('anomaly'), conf=m['conf'], timing_est=bool(m.get('timing_est')),
        validation=bool(m.get('validation')), note=m.get('note'), src=m['src'], fairing_desc=fdesc,
        az=r['az'], traj=r['traj'], events=evs, fair=r['fair'], halves=r['halves'],
        splash=dict(**r['splash'], ocean=oc, near=near), intdes=INTDES.get(m['id']), namehint=NAMEHINT.get(m['id']),
        classified=m['id'] in CLASSIFIED, oclass=oclass(m), customer=CUSTOMER.get(m['id'],'Amazon'), site_code=m['site'], ellipse=r['ellipse'], mc_n=r['mc_n'], fit_cost=r['fit_cost']))

out.sort(key=lambda x: x['date'])
json.dump(dict(generated='2026-12-04', missions=out, validation_zone=[
    [26.8461, 136.6428], [26.9925, 136.65], [27.8978, 137.2025], [27.8667, 137.85], [26.9294, 139.3586],
    [26.7497, 139.35], [25.8597, 138.7953], [25.89, 138.17]]), open('data.json', 'w'), separators=(',', ':'))
print(len(out), 'missions written', round(len(open('data.json').read()) / 1024), 'KB')
for o in out:
    print(f"{o['id']:9s} {o['status']:8s} fair T+{o['fair']['t']} {o['fair']['h']} km  splash {o['splash']['lat']:.2f},{o['splash']['lon']:.2f}  {o['splash']['range']} km  {o['splash']['near']}  ell {o['ellipse']['a']:.0f}x{o['ellipse']['b']:.0f}")
