"""Mission database: Beyond Gravity-fairing launches 2025-2026 (Ariane 6, Vega C, Atlas V 5-m, Vulcan, H3-24W)."""
import math

SITES = {
    'ELA4': dict(name='ELA-4, Guiana Space Centre (Kourou)', lat=5.2614, lon=-52.7852),
    'ELV': dict(name='ELV/SLV, Guiana Space Centre (Kourou)', lat=5.2363, lon=-52.7750),
    'SLC41': dict(name='SLC-41, Cape Canaveral SFS', lat=28.5834, lon=-80.5830),
    'LP2': dict(name='Yoshinobu LP-2, Tanegashima', lat=30.4009, lon=130.9749),
}


def inertial_az(inc, lat, north=True):
    s = math.cos(math.radians(inc)) / math.cos(math.radians(lat))
    s = max(-1, min(1, s))
    a = math.degrees(math.asin(s))
    if inc > 90:  # retrograde: northbound heading west of north
        return (360 + a) % 360 if north else 180 - a
    return a if north else 180 - a


def mmss(s):
    p = s.split(':')
    return int(p[0]) * 60 + float(p[1])


# --- Each mission: vehicle family, config, timeline (official where cited), fit targets, metadata ----
M = []

def add(**k):
    M.append(k)

# ======================= ARIANE 6 =======================
A6_SRC = 'Arianespace / ArianeGroup launch kit'
add(id='VA263', date='2025-03-06T16:24:00Z', veh='A62', name='CSO-3', payload='CSO-3 (French MoD optical recon.)',
    pay_kg=3600, fairing='short', site='ELA4', inc=98.0, orbit='SSO ~800 km', north=True,
    ev=dict(boost_sep=138, fair=270, ms_sep=466, ue_ign=474, end=1250), target_alt=450e3,
    fit=dict(h_boost=65, h_fair=150, h_ms=270), conf='high',
    status='SUCCESS', anomaly=None,
    src=[('VA263 launch kit (flight sequence, altitudes)', 'https://www.ariane.group/app/uploads/sites/4/2025/03/PRESS_KIT_VA263_EN_FINAL_6_March.pdf')],
    note='First commercial Ariane 6. Kit lists fairing separation at H0+4:30 at ~150 km (later than other flights).')
add(id='VA264', date='2025-08-13T00:37:00Z', veh='A62', name='MetOp-SG A1', payload='MetOp-SG A1 (EUMETSAT, with Sentinel-5)',
    pay_kg=4000, fairing='short', site='ELA4', inc=98.7, orbit='SSO ~800 km', north=True,
    ev=dict(boost_sep=135, fair=212, ms_sep=462, ue_ign=470, end=1250), target_alt=450e3,
    fit=dict(h_boost=60, h_fair=110), conf='high', status='SUCCESS', anomaly=None,
    src=[('VA264 launch kit', 'https://sky-brokers.com/wp-content/uploads/2025/08/Arianespace-Launchkit-VA264-Metop-SGA1.pdf')],
    note='Kit: ESR separation H0+2:15 at 60 km, fairing H0+3:32 at 110 km.')
add(id='VA265', date='2025-11-04T21:02:00Z', veh='A62', name='Sentinel-1D', payload='Copernicus Sentinel-1D',
    pay_kg=2200, fairing='short', site='ELA4', inc=98.2, orbit='SSO 693 km', north=True,
    ev=dict(boost_sep=134, fair=208, ms_sep=463, ue_ign=471, end=1250), target_alt=450e3,
    fit=dict(h_boost=60), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA265 launch kit', 'https://ariane.group/app/uploads/2025/11/LAUNCH-KIT-VA265-EN_FINAL-.pdf'),
         ('NSF launch report (T+03:28 fairing)', 'https://www.nasaspaceflight.com/2025/11/sentinel-1d-launch/')])
add(id='VA266', date='2025-12-17T05:01:00Z', veh='A62', name='Galileo L14', payload='Galileo SAT 33 & 34',
    pay_kg=1900, fairing='short', site='ELA4', inc=57.0, orbit='MEO 22,922 km', north=True,
    ev=dict(boost_sep=134, fair=210, ms_sep=465, ue_ign=473, end=1300), target_alt=300e3,
    fit=dict(h_boost=60), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA266 launch kit', 'https://www.ariane.group/app/uploads/2025/12/LAUNCH-KIT-VA266-EN_FINAL.pdf')])
add(id='VA267', date='2026-02-12T16:45:00Z', veh='A64', booster='P120C', name='Amazon Leo LE-01', payload='32 Amazon Leo satellites',
    pay_kg=20000, fairing='long', site='ELA4', inc=51.9, orbit='LEO 465 km', north=True,
    ev=dict(boost_sep=145, fair=191, ms_sep=463, ue_ign=472, end=1300), target_alt=300e3,
    fit=dict(h_boost=60), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA267 launch kit', 'https://www.ariane.group/app/uploads/2026/02/LAUNCH-KIT-VA267-EN_FINAL.pdf')],
    note='First Ariane 64 and first 20 m long fairing.')
add(id='VA268', date='2026-04-30T08:57:00Z', veh='A64', booster='P120C', name='Amazon Leo LE-02', payload='32 Amazon Leo satellites',
    pay_kg=20000, fairing='long', site='ELA4', inc=51.9, orbit='LEO 465 km', north=True,
    ev=dict(boost_sep=143, fair=194, ms_sep=466, ue_ign=474, end=1300), target_alt=300e3,
    fit=dict(h_boost=60), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA268 launch kit', 'https://www.ariane.group/app/uploads/2026/04/launch-kit-va268-en_final_launch-april-30.pdf')])
add(id='VA269', date='2026-06-17T12:21:00Z', veh='A64', booster='P160C', name='Amazon Leo LE-03', payload='36 Amazon Leo satellites',
    pay_kg=21800, fairing='long', site='ELA4', inc=51.9, orbit='LEO 465 km', north=True,
    ev=dict(boost_sep=141, fair=191, ms_sep=471, ue_ign=479, end=1300), target_alt=300e3,
    fit=dict(h_boost=62), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA269 launch kit', 'https://www.ariane.group/app/uploads/2026/06/launch-kit-va269-en_final.pdf')],
    note='First flight of P160C boosters; heaviest Ariane payload to date.')
add(id='VA270', date='2026-08-27T20:11:00Z', veh='A62', name='MTG-I2', payload='Meteosat Third Generation Imager-2',
    pay_kg=3800, fairing='short', site='ELA4', inc=6.0, orbit='GTO 250 x 35,666 km', north=True, az_override=90.0,
    ev=dict(boost_sep=135, fair=211, ms_sep=469, ue_ign=478, end=1308), target_alt=250e3,
    fit=dict(h_boost=60), conf='medium', status='SUCCESS', anomaly=None,
    src=[('VA270 launch kit', 'https://www.ariane.group/app/uploads/2026/08/launch-kit-va270-en_final.pdf')],
    note='First Ariane 6 GTO mission.')
add(id='VA271', date='2026-11-24T11:14:00Z', veh='A64', booster='P160C', name='Amazon Leo LE-04', payload='36 Amazon Leo satellites',
    pay_kg=21800, fairing='long', site='ELA4', inc=51.9, orbit='LEO ~460 km', north=True,
    ev=dict(boost_sep=141, fair=191, ms_sep=471, ue_ign=479, end=1300), target_alt=300e3,
    fit=dict(h_boost=62), conf='low', status='SUCCESS', anomaly=None, timing_est=True,
    src=[('Arianespace VA271 result (ASD News)', 'https://asdnews.com/news/defense/2026/11/24/arianespace-successfully-launches-another-36-amazon-leo-satellites-ariane6s-10th-flight')],
    note='Launch kit timings not retrieved; event times assumed identical to VA269 (same vehicle/payload class). Launch slipped one day after a ground-system issue (not a flight anomaly).')
add(id='VA272', date='2026-12-18T00:36:00Z', veh='A62', name='MetOp-SG B1 (planned)', payload='MetOp-SG B1 (EUMETSAT)',
    pay_kg=4000, fairing='short', site='ELA4', inc=98.7, orbit='SSO ~820 km', north=True,
    ev=dict(boost_sep=135, fair=212, ms_sep=462, ue_ign=470, end=1250), target_alt=450e3,
    fit=dict(h_boost=60, h_fair=110), conf='low', status='PLANNED', anomaly=None, timing_est=True,
    src=[('ESA Ariane 6 page (next launch)', 'https://www.esa.int/missions/about-us/directorates/space-transportation/ariane/ariane-6')],
    note='Pre-launch prediction using the VA264 (MetOp-SG A1) profile.')

# ======================= VEGA C =======================
add(id='VV26', date='2025-04-29T09:15:00Z', veh='VEGAC', name='Biomass', payload='ESA Biomass Earth Explorer',
    pay_kg=1240, site='ELV', inc=98.0, orbit='SSO 666 km', north=True,
    ev=dict(s1_sep=145, s2_sep=271, fair=283, s3_sep=430, end=1100), target_alt=300e3,
    conf='medium', status='SUCCESS', anomaly=None,
    src=[('CNES VV26 mission page', 'https://centrespatialguyanais.cnes.fr/en/vv26-mission-nutshell'),
         ('Launch Library timeline', 'https://www.spacelaunchschedule.com/launch/vega-c-biomass/')])
add(id='VV27', date='2025-07-26T02:03:00Z', veh='VEGAC', name='CO3D + MicroCarb', payload='4x CO3D (Airbus/CNES) + MicroCarb (CNES)',
    pay_kg=1650, site='ELV', inc=97.4, orbit='SSO ~500 km', north=True,
    ev=dict(s1_sep=143, s2_sep=267, fair=279, s3_sep=435, end=1100), target_alt=300e3,
    conf='medium', status='SUCCESS', anomaly=None,
    src=[('ESA VV27 live timeline', 'https://www.esa.int/Enabling_Support/Space_Transportation/Vega/Watch_live_Vega-C_to_launch_CO3D_and_MicroCarb')])
add(id='VV28', date='2025-12-01T17:21:00Z', veh='VEGAC', name='KOMPSAT-7', payload='KOMPSAT-7 (KARI)',
    pay_kg=2000, site='ELV', inc=97.7, orbit='SSO ~576 km', north=True,
    ev=dict(s1_sep=149, s2_sep=275, fair=286, s3_sep=441, end=1100), target_alt=300e3,
    conf='medium', status='SUCCESS', anomaly=None,
    src=[('Arianespace VV28 launch kit', 'https://sky-brokers.com/wp-content/uploads/2025/11/Arianespace-Launchkit-VV28-KOMPSat-7.pdf'),
         ('Launch Library timeline', 'https://www.spacelaunchschedule.com/launch/vega-c-kompsat-7/')],
    note='First flight of the Beyond Gravity Fairing Acoustic Protection system.')
add(id='VV29', date='2026-05-19T03:52:00Z', veh='VEGAC', name='SMILE', payload='ESA-CAS SMILE',
    pay_kg=2250, site='ELV', inc=98.0, orbit='LEO 700 km (then HEO)', north=True,
    ev=dict(s1_sep=144, s2_sep=268, fair=280, s3_sep=436, end=1100), target_alt=300e3,
    conf='low', status='SUCCESS', anomaly=None, timing_est=True,
    src=[('ESA SMILE launch timeline', 'https://www.esa.int/Science_Exploration/Space_Science/Smile/How_to_follow_the_Smile_launch_live')],
    note='ESA gives fairing opening at ~T+4 min; seconds estimated from VV27. First Vega C flight operated by Avio.')
add(id='VV30', date='2026-09-15T01:21:00Z', veh='VEGAC', name='Sentinel-3C + FLEX', payload='Copernicus Sentinel-3C + ESA FLEX (Vespa)',
    pay_kg=2150, site='ELV', inc=98.6, orbit='SSO ~815 km', north=True,
    ev=dict(s1_sep=147, s2_sep=273, fair=284, s3_sep=439, end=1100), target_alt=300e3,
    conf='low', status='SUCCESS', anomaly=None, timing_est=True,
    src=[('ESA press release', 'https://www.esa.int/Newsroom/Press_Releases/FLEX_and_Sentinel-3C_launched')],
    note='Event times estimated from VV28 (similar mass).')
add(id='VV31', date='2026-12-24T12:00:00Z', veh='VEGAC', name='IRIDE (planned)', payload='IRIDE constellation satellites (ASI)',
    pay_kg=1200, site='ELV', inc=97.5, orbit='SSO (TBC)', north=True,
    ev=dict(s1_sep=143, s2_sep=267, fair=279, s3_sep=435, end=1100), target_alt=300e3,
    conf='low', status='PLANNED', anomaly=None, timing_est=True,
    src=[('European Spaceflight', 'https://europeanspaceflight.com/next-vega-c-launch-edges-closer-to-christmas-day-as-satellites-arrive-late/')],
    note='Pre-launch prediction; launch date not fixed (Avio: toward Christmas 2026).')

# ======================= ATLAS V 551 (5-m Beyond Gravity fairing) =======================
KSRC = [('NSF KA-01 report (SRB 1:46, PLF just after 3:00, BECO ~4:23)', 'https://www.nasaspaceflight.com/2025/04/kuiper-ka01/'),
        ('Amazon Leo mission log', 'https://www.aboutamazon.com/news/innovation-at-amazon/project-kuiper-satellite-rocket-launch-progress-updates')]
for (mid, date, name, n, pay) in [
        ('KA-01', '2025-04-28T23:01:00Z', 'Kuiper KA-01', 27, 16500), ('KA-02', '2025-06-23T10:54:00Z', 'Kuiper KA-02', 27, 16500),
        ('KA-03', '2025-09-25T12:09:00Z', 'Kuiper KA-03', 27, 16500), ('LA-04', '2025-12-16T08:28:00Z', 'Amazon Leo LA-04', 27, 16500),
        ('LA-05', '2026-04-04T05:46:00Z', 'Amazon Leo LA-05', 29, 17200), ('LA-06', '2026-04-28T00:53:00Z', 'Amazon Leo LA-06', 29, 17200),
        ('LA-07', '2026-05-29T23:53:00Z', 'Amazon Leo LA-07', 29, 17200), ('LA-08', '2026-07-02T04:30:00Z', 'Amazon Leo LA-08', 29, 17200)]:
    add(id=mid, date=date, veh='AV551', name=name, payload=f'{n} Amazon Leo (Kuiper) satellites', pay_kg=pay,
        fairing='medium', site='SLC41', inc=51.9, orbit='LEO ~450 km', north=True,
        ev=dict(srb_sep=106, fair=185, beco=263, sep=269, mes=279, end=640), target_alt=300e3,
        conf='medium' if mid == 'KA-01' else 'low', timing_est=(mid != 'KA-01'), status='SUCCESS', anomaly=None, src=KSRC,
        note=('Final Atlas V 551 flight.' if mid == 'LA-08' else None))
add(id='VS3F2', date='2025-11-14T03:04:00Z', veh='AV551', name='ViaSat-3 F2', payload='ViaSat-3 Flight 2 (Boeing 702MP+)',
    pay_kg=6400, fairing='short', site='SLC41', inc=27.0, orbit='GTO (optimised)', north=True, az_override=95.0,
    ev=dict(srb_sep=108, fair=205, beco=262, sep=268, mes=278, end=640), target_alt=185e3,
    conf='low', timing_est=True, status='SUCCESS', anomaly=None,
    src=[('ULA mission page', 'https://www.ulalaunch.com/missions/next-launch/atlas-v-viasat-3-f2'),
         ('Atlas V Mission Planner\'s Guide (551 GTO PFJ ~212 s)', 'https://spacecraft.ssl.umd.edu/design_lib/Atlas5.pl.guide.pdf')],
    note='Prior scrub on 5 Nov from a booster LOX vent-valve issue (ground, not flight).')

# ======================= VULCAN =======================
add(id='USSF-106', date='2025-08-13T00:56:00Z', veh='VC4S', name='USSF-106 (NTS-3)', payload='NTS-3 + USSF payloads, direct GSO',
    pay_kg=2600, fairing='standard', site='SLC41', inc=27.0, orbit='Direct GSO', north=True, az_override=90.0,
    ev=dict(srb_sep=95, beco=298, sep=304, mes=314, fair=322, end=640), target_alt=185e3,
    conf='low', timing_est=True, status='SUCCESS', anomaly=None,
    src=[('ULA mission page', 'https://www.ulalaunch.com/missions/next-launch/vulcan-ussf-106'),
         ('ULA live updates (staging + PLF jettison ~T+5:30)', 'https://forum.nasaspaceflight.com/index.php?topic=51955.220')])
add(id='USSF-87', date='2026-02-12T09:22:00Z', veh='VC4S', name='USSF-87 (GSSAP)', payload='GSSAP + ESPA payloads, direct GSO',
    pay_kg=5000, fairing='standard', site='SLC41', inc=27.0, orbit='Direct GSO', north=True, az_override=90.0,
    ev=dict(srb_sep=97, beco=297, sep=303, mes=313, fair=321, end=640), target_alt=185e3,
    conf='medium', status='ANOMALY', anomaly=dict(
        kind='SRB nozzle burn-through', t=69, severity='partial',
        text='One of four Northrop Grumman GEM 63XL boosters suffered a nozzle burn-through (~T+69 s), giving reduced, asymmetric thrust. The core stage and Centaur V compensated and the payloads reached GSO. Second GEM 63XL nozzle anomaly after Cert-2 (Oct 2024); the Space Force suspended Vulcan NSSL launches pending investigation, and Vulcan did not fly again for nine months.'),
    src=[('NSF launch report (SRB sep T+1:37, BECO 4:57, sep 5:03)', 'https://www.nasaspaceflight.com/2026/02/ussf-87-launch/'),
         ('SpaceNews', 'https://spacenews.com/ulas-vulcan-launches-u-s-space-force-mission-to-geosynchronous-orbit/'),
         ('Spaceflight Now', 'https://spaceflightnow.com/2026/02/12/vulcan-suffers-solid-rocket-booster-problem-during-ussf-87-launch/')])
add(id='LV-01', date='2026-11-15T17:40:30Z', veh='VC6L', name='Amazon Leo LV-01', payload='40 Amazon Leo satellites (lost)',
    pay_kg=22700, fairing='long', site='SLC41', inc=51.9, orbit='LEO (not reached)', north=True,
    ev=dict(srb_sep=92, beco=305, sep=311, mes=321, fair=329, fail=600, end=1500), target_alt=250e3,
    conf='low', timing_est=True, status='FAILURE', anomaly=dict(
        kind='Booster under-performance -> orbit not reached', t=20, severity='failure',
        text='Maiden VC6L (six GEM 63XL, 21.3 m fairing, LEO Centaur V). SRBs and payload fairing separated, but ULA reports a significant shortfall in first-stage performance: preliminary data point to inadequate fuel supply to the BE-4 engines. Staging occurred low and slow; Centaur V could not make up the deficit and ULA declared an anomaly ~10 min into flight. All 40 Amazon Leo satellites lost. Root cause still under investigation.'),
    src=[('NSF', 'https://www.nasaspaceflight.com/2026/11/amazon-leo-lv-01/'),
         ('Spaceflight Now - fuel supply finding', 'https://spaceflightnow.com/2026/11/18/vulcan-failure-investigation-focuses-on-inadequate-fuel-supply-to-booster-engines/'),
         ('Via Satellite (fairing jettison confirmed on webcast)', 'https://www.satellitetoday.com/launch/2026/11/15/ula-set-to-return-vulcan-to-flight-in-first-amazon-leo-launch/')],
    note='Trajectory after staging is a notional reconstruction of an under-performing flight; treat the fairing and vehicle impact areas as indicative only.')

# ======================= H3-24W (Beyond Gravity W-type fairing, HTV-X missions only) =======================
add(id='H3-F7', date='2025-10-26T00:00:15Z', veh='H3_24W', name='HTV-X1', payload='HTV-X1 ISS cargo spacecraft',
    pay_kg=16600, site='LP2', inc=51.6, orbit='200 x 300 km, 51.6 deg', north=True, az_override=114.0,
    ev=dict(srb_sep=117, fair=175, meco=292, sep=299, ign2=312, end=843), target_alt=290e3,
    conf='high', status='SUCCESS', anomaly=None, validation=True,
    src=[('JAXA H3 F7 launch plan (sequence, altitudes, drop zones)', 'https://www.jaxa.jp/press/2025/08/files/20250822-1_01.pdf'),
         ('Beyond Gravity H3 fairing', 'https://www.beyondgravity.com/en/node/481')],
    note='Validation case: JAXA publishes altitude/velocity at each event and the official fairing drop zone.')
