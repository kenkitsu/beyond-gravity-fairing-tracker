# Snapshot of 2027 launches on vehicles that fly a Beyond Gravity fairing, from Launch Library 2 (The Space Devs),
# taken 2026-12-05. The deployed app refreshes this list at runtime from the same API; this snapshot is the fallback.
# Excluded: Atlas V N22 (Starliner flies without a payload fairing), Vega-E (fairing supplier not confirmed),
# H3 flights without the wide W fairing.
import json

LL2 = 'https://ll.thespacedevs.com/2.2.0/launch/upcoming/?search='
# (name, payload/mission, config, net, precision, site, orbit class, inclination or None, customer/type)
U = [
 ('Galileo L15', 'Galileo FOC FM28 & FM31', 'Ariane 62', '2027-02-28', 'month', 'ELA4', 'MEO', 57.0, 'EU / ESA'),
 ('PLATO', 'ESA PLATO exoplanet telescope', 'Ariane 62', '2027-03-31', 'month', 'ELA4', 'Deep space / L2', None, 'ESA'),
 ('Galileo L16', 'Galileo FOC FM29 & FM30', 'Ariane 62', '2027-03-31', 'quarter', 'ELA4', 'MEO', 57.0, 'EU / ESA'),
 ('Hellas Sat 5', 'Hellas Sat 5', 'Ariane 64', '2027-12-31', 'year', 'ELA4', 'GTO / GSO', 6.0, 'Hellas Sat'),
 ('OneWeb batch', 'Eutelsat OneWeb satellites', 'Ariane 64', '2027-12-31', 'year', 'ELA4', 'LEO constellation', 87.9, 'Eutelsat OneWeb'),
 ('Optus-11', 'Optus-11', 'Ariane 64', '2027-12-31', 'year', 'ELA4', 'GTO / GSO', 6.0, 'Optus'),
 ('NEXUS-1', 'NEXUS-1 mission-extension vehicle', 'Ariane 6', '2027-12-31', 'half-year', 'ELA4', 'GTO / GSO', 6.0, 'Mission extension'),
 ('KOMPSAT-6 & PLATiNO-1', 'KOMPSAT-6 + PLATiNO-1', 'Vega C', '2027-04-30', 'month', 'ELV', 'SSO / polar', 97.7, 'KARI / ASI'),
 ('CSG-4', 'COSMO-SkyMed Second Generation 4', 'Vega C', '2027-06-30', 'half-year', 'ELV', 'SSO / polar', 97.9, 'ASI'),
 ('PLATiNO-2', 'PLATiNO-2', 'Vega C', '2027-11-30', 'month', 'ELV', 'SSO / polar', 97.5, 'ASI'),
 ('Sentinel CO2M-A', 'Copernicus CO2M-A', 'Vega C', '2027-11-30', 'month', 'ELV', 'SSO / polar', 98.2, 'ESA / EU Copernicus'),
 ('CRISTAL-A', 'Copernicus CRISTAL-A', 'Vega C', '2027-12-31', 'quarter', 'ELV', 'SSO / polar', 92.0, 'ESA / EU Copernicus'),
 ('Amazonia-1B', 'Amazonia-1B', 'Vega C', '2027-12-31', 'year', 'ELV', 'SSO / polar', 98.4, 'INPE'),
 ('FORMOSAT-8C', 'FORMOSAT-8C', 'Vega C', '2027-12-31', 'year', 'ELV', 'SSO / polar', 97.6, 'TASA'),
 ('FORUM', 'ESA FORUM Earth Explorer', 'Vega C', '2027-12-31', 'year', 'ELV', 'SSO / polar', 98.7, 'ESA'),
 ('IRIDE 2', 'IRIDE constellation, second batch', 'Vega C', '2027-12-31', 'year', 'ELV', 'SSO / polar', 97.5, 'ASI'),
 ('USSF-95', 'USSF-95', 'Vulcan', '2027-06-30', 'quarter', 'SLC41', 'Not public', None, 'US Space Force'),
 ('Dream Chaser CRS-2 F1', 'Dream Chaser "Tenacity" cargo flight 1', 'Vulcan VC4L', '2027-06-30', 'quarter', 'SLC41', 'ISS', 51.6, 'Sierra Space / NASA'),
 ('NROL-88', 'NROL-88', 'Vulcan VC4S', '2027-06-30', 'year', 'SLC41', 'Not public', None, 'NRO'),
 ('NROL-100', 'NROL-100', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'NRO'),
 ('NROL-109', 'NROL-109', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'NRO'),
 ('NROL-56', 'NROL-56', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'NRO'),
 ('NROL-64', 'NROL-64', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'NRO'),
 ('NROL-73', 'NROL-73', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'NRO'),
 ('NROL-83', 'NROL-83', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'NRO'),
 ('SDA T1 Tracking B', 'SDA Tranche 1 Tracking Layer B', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'SDA'),
 ('SDA T1 Tracking E', 'SDA Tranche 1 Tracking Layer E', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'SDA'),
 ('SDA T2 Transport B', 'SDA Tranche 2 Transport Layer B', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'SDA'),
 ('SILENTBARKER 2', 'SILENTBARKER 2 / NROL-118', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'NRO / USSF'),
 ('STP-5', 'Space Test Program 5', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'US Space Force'),
 ('USSF-114', 'USSF-114', 'Vulcan', '2027-12-31', 'year', 'SLC3E', 'Not public', None, 'US Space Force'),
 ('USSF-16', 'USSF-16', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'US Space Force'),
 ('USSF-23', 'USSF-23', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'US Space Force'),
 ('USSF-43', 'USSF-43', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'US Space Force'),
 ('USSF-57', 'USSF-57', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'Not public', None, 'US Space Force'),
 ('Dream Chaser CRS-2 F2', 'Dream Chaser cargo flight 2', 'Vulcan VC4L', '2027-12-31', 'year', 'SLC41', 'ISS', 51.6, 'Sierra Space / NASA'),
 ('WGS-11', 'Wideband Global SATCOM 11', 'Vulcan', '2027-12-31', 'year', 'SLC41', 'GTO / GSO', 27.0, 'US Space Force'),
 ('HTV-X2', 'HTV-X2 ISS cargo spacecraft', 'H3-24W', '2027-12-31', 'year', 'LP2', 'ISS', 51.6, 'JAXA'),
 ('HTV-X3', 'HTV-X3 ISS cargo spacecraft', 'H3-24W', '2027-12-31', 'year', 'LP2', 'ISS', 51.6, 'JAXA'),
]
FAM = lambda c: 'Ariane 6' if c.startswith('Ariane') else 'Vega C' if c.startswith('Vega') else 'Vulcan' if c.startswith('Vulcan') else 'H3' if c.startswith('H3') else 'Atlas V'
SEARCH = {'Ariane 6': 'Ariane%206', 'Vega C': 'Vega', 'Vulcan': 'Vulcan', 'H3': 'H3'}
d = json.load(open('data.json'))
d['upcoming'] = [dict(id='U27-%02d' % (i + 1), name=n, payload=p, config=c, family=FAM(c), date=dt + 'T12:00:00Z', prec=pr, site_code=s,
                      oclass=oc, inc=inc, customer=cu, src=[['Launch Library 2 (The Space Devs), snapshot 2026-12-05', LL2 + SEARCH[FAM(c)]]])
                 for i, (n, p, c, dt, pr, s, oc, inc, cu) in enumerate(U)]
d['upcoming_snapshot'] = '2026-12-05'
d['changelog'] = [
 ['2026-12-05', 'v2.4', 'Data-quality badges, methodology and changelog pages, uncertainty band on the profile, shareable links, exports (GeoJSON, KML, CSV, report), launch comparison, statistics, countdown and calendar export, 2027 launches imported as predicted from Launch Library 2.'],
 ['2026-12-05', 'v2.3', 'Renamed Fairing Tracker. New top bar and logo, real-Sun day/night Earth with city lights, light theme, loading screen, panel animations.'],
 ['2026-12-05', 'v2.2', 'Collapsible panels and inspector sections. Follow-fairing camera fixed near splashdown.'],
 ['2026-12-04', 'v2.1', 'Payload orbits drawn in the ASTRA-TRACK style with ground track and footprint; modelled orbits when CelesTrak is unreachable. Data: MTG-I2 international designator 2026-198 added.'],
 ['2026-12-04', 'v2.0', 'Filters, locked camera modes and live CelesTrak payload orbits.'],
 ['2026-12-04', 'v1.0', '29 Beyond Gravity fairing flights of 2025-26 reconstructed with fairing jettison, splashdown and 3-sigma impact ellipses. Data: Atlas V and Vulcan display trajectories end at T+640 s; LV-01 modelled as a low, slow failed ascent.'],
]
json.dump(d, open('data.json', 'w'), separators=(',', ':'))
print(len(d['upcoming']), 'upcoming launches')
