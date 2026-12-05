import json, math, sys, time
import numpy as np
from scipy.optimize import minimize
from sim import *
from missions import M, SITES, inertial_az

RNG = np.random.default_rng(42)


def norm_element(e):
    """Re-normalise mass flow so that integral of shape*throttle over the burn equals the propellant."""
    if e.t_on is None or e.prop <= 0:
        return e
    ts = np.linspace(e.t_on, e.t_off, 400)
    vals = []
    for t in ts:
        tau = (t - e.t_on) / (e.t_off - e.t_on)
        vals.append((e.profile(tau) if e.profile else 1.0) * (e.throttle_fn(t) if e.throttle_fn else 1.0))
    integ = np.trapezoid(vals, ts)
    e.mdot_nom = e.prop / integ
    return e


FAIRINGS = {  # mass kg, diameter m, length m (approximate public values)
    ('A6', 'short'): (1350, 5.4, 14.0), ('A6', 'long'): (1800, 5.4, 20.0),
    ('VEGAC', None): (800, 3.3, 9.3),
    ('AV', 'short'): (3524, 5.4, 20.7), ('AV', 'medium'): (4003, 5.4, 23.4),
    ('VUL', 'standard'): (2600, 5.4, 15.5), ('VUL', 'long'): (3600, 5.4, 21.3),
    ('H3', 'W'): (2200, 5.4, 16.4),
}


def build_vehicle(m, degrade=True):
    s = SITES[m['site']]
    ev = m['ev']
    az = m.get('az_override') or inertial_az(m['inc'], s['lat'], m.get('north', True))
    v = dict(lat=s['lat'], lon=s['lon'], az=az, cd=0.35, t_vert=8, t_kickdur=10)
    E = []
    fam = m['veh']
    if fam in ('A62', 'A64'):
        nb = 2 if fam == 'A62' else 4
        if m.get('booster') == 'P160C':
            bp, bd = 156e3, 12.5e3
        else:
            bp, bd = 142e3, 11.5e3
        tb = ev['boost_sep']
        E.append(Element('ESR', bd, bp, 0, tb - 5, 279, 250, tb, n=nb, profile=lambda x: 1.12 - 0.24 * x))
        E.append(Element('LLPM', 17e3, 150e3, -7, ev['ms_sep'] - 6, 431, 320, ev['ms_sep']))
        ulpm_burn = min(31e3 / 40.0, ev['end'] - ev['ue_ign'])
        E.append(Element('ULPM', 5.5e3, 40.0 * ulpm_burn, ev['ue_ign'], ev['ue_ign'] + ulpm_burn, 457, 457))
        fm, fd, fl = FAIRINGS[('A6', m['fairing'])]
        E.append(Element('Fairing', fm, t_drop=ev['fair']))
        E.append(Element('Payload+adapters', m['pay_kg'] + (700 if fam == 'A62' else 1200)))
        v.update(area=22.9 + nb * 9.1, t_gt_end=tb, t_upper=ev['ue_ign'])
        fkey = ('A6', m['fairing'])
        stage_t = ev['ms_sep']
    elif fam == 'VEGAC':
        E.append(Element('P120C', 12.9e3, 141.6e3, 0, ev['s1_sep'] - 4, 279, 250, ev['s1_sep'], profile=lambda x: 1.12 - 0.24 * x))
        E.append(Element('Z40', 4.3e3, 36.2e3, ev['s1_sep'] + 1, ev['s2_sep'] - 4, 293.5, 293.5, ev['s2_sep']))
        E.append(Element('Z9', 1.3e3, 10.6e3, ev['s2_sep'] + 4, ev['s3_sep'] - 4, 295.9, 295.9, ev['s3_sep']))
        E.append(Element('AVUM+', 0.69e3, 0.74e3, ev['s3_sep'] + 30, ev['s3_sep'] + 30 + 0.74e3 / 0.78, 315, 315))
        fm, fd, fl = FAIRINGS[('VEGAC', None)]
        E.append(Element('Fairing', fm, t_drop=ev['fair']))
        E.append(Element('Payload+adapter', m['pay_kg'] + 150))
        v.update(area=9.1, t_gt_end=ev['s1_sep'], t_upper=ev['s3_sep'] + 30)
        fkey = ('VEGAC', None)
        stage_t = ev['s3_sep']
    elif fam == 'AV551':
        beco = ev['beco']
        thr = lambda t: 1.0 if t < 25 else (0.85 if t < 70 else (1.0 if t < 150 else 0.70))
        E.append(Element('CCB', 21.05e3, 284.45e3, -2.7, beco, 338.4, 311.3, ev['sep'], throttle_fn=thr))
        E.append(Element('GEM-63', 5.1e3, 44.2e3, 0, 94, 279, 245, ev['srb_sep'], n=5, profile=lambda x: 1.1 - 0.2 * x))
        E.append(Element('Centaur', 2.3e3 + 0.9e3, 20.8e3, ev['mes'], ev['mes'] + 900, 449.7, 449.7))
        fm, fd, fl = FAIRINGS[('AV', m['fairing'])]
        E.append(Element('Fairing', fm, t_drop=ev['fair']))
        E.append(Element('Payload+adapter', m['pay_kg'] + 400))
        v.update(area=33.0, t_gt_end=ev['srb_sep'], t_upper=ev['mes'])
        fkey = ('AV', m['fairing'])
        stage_t = beco
    elif fam in ('VC4S', 'VC6L'):
        nb = 4 if fam == 'VC4S' else 6
        beco = ev['beco']
        lv01 = m['id'] == 'LV-01' and degrade
        def thr(t, lv01=lv01):
            base = 1.0 if t < 50 else (0.90 if t < 75 else (1.0 if t < 200 else 0.80))
            if lv01 and t > 20:
                base *= 0.85  # notional booster thrust shortfall (inadequate fuel supply to BE-4s)
            return base
        E.append(Element('Vulcan booster', 27e3, 420e3, -5, beco, 347, 318, ev['sep'], throttle_fn=thr))
        srb_thr = None
        if m['id'] == 'USSF-87':
            srb_thr = lambda t: 1.0 if t < 69 else 0.9  # one of 4 GEM 63XL degraded after nozzle burn-through
        E.append(Element('GEM 63XL', 5.5e3, 47.3e3, 0, 88, 286, 262, ev['srb_sep'], n=nb, profile=lambda x: 1.3 - 0.6 * x, throttle_fn=srb_thr))
        cprop = 40e3 if fam == 'VC6L' else 54e3
        t_off = ev.get('fail', ev['mes'] + cprop / 47.8)
        E.append(Element('Centaur V', 5.5e3, 47.8 * (t_off - ev['mes']), ev['mes'], t_off, 453.8, 453.8))
        if 'fail' in ev:  # unburnt propellant stays on board
            E[-1].dry += cprop - 47.8 * (t_off - ev['mes'])
        fm, fd, fl = FAIRINGS[('VUL', m['fairing'])]
        E.append(Element('Fairing', fm, t_drop=ev['fair']))
        E.append(Element('Payload', m['pay_kg'] + 500))
        v.update(area=22.9 + nb * 2.0, t_gt_end=ev['srb_sep'], t_upper=ev['mes'])
        fkey = ('VUL', m['fairing'])
        stage_t = beco
    elif fam == 'H3_24W':
        E = [Element('SRB-3', 9.0e3, 66.8e3, 0, 108, 275, 245, 117, n=4, profile=lambda x: 1.15 - 0.3 * x),
             Element('Stage1', 20e3, 207e3, -5, 292, 418, 355, 299),
             Element('Stage2', 4e3, 23e3, 312, 825, 448, 448),
             Element('FairingW', 2.2e3, t_drop=175), Element('HTV-X1+PSS', 16.6e3)]
        v.update(area=4 * 1.0 + 21.8, t_vert=10, t_kickdur=8, t_gt_end=125, t_upper=312)
        fkey = ('H3', 'W')
        stage_t = 299
    for e in E:
        norm_element(e)
    v['elements'] = E
    return v, fkey, stage_t


def flux(st):
    return 0.5 * rho(st['h']) * st['v_rel'] ** 3


FLUX_REF = None


def objective_terms(m, st, stage_t):
    ev = m['ev']
    fam = m['veh']
    terms = []
    fit = m.get('fit', {})
    if fam in ('A62', 'A64'):
        terms.append(((st[ev['boost_sep']]['h'] / 1e3 - fit.get('h_boost', 60)) / 3.0))
        if 'h_fair' in fit:
            terms.append(((st[ev['fair']]['h'] / 1e3 - fit['h_fair']) / 3.0))
        elif FLUX_REF:
            terms.append(math.log(max(flux(st[ev['fair']]), 1e-3) / FLUX_REF) / 0.35)
        if 'h_ms' in fit:
            terms.append(((st[ev['ms_sep']]['h'] / 1e3 - fit['h_ms']) / 5.0))
        else:
            terms.append((st[ev['ms_sep']]['gamma'] - 1.5) / 3.0)
    elif fam == 'VEGAC':
        terms.append((st[ev['s1_sep']]['h'] / 1e3 - 60) / 4.0)
        terms.append((st[ev['s2_sep']]['h'] / 1e3 - 127) / 6.0)
        terms.append((st[ev['s3_sep']]['h'] / 1e3 - 195) / 8.0)
    elif fam == 'AV551':
        terms.append((st[ev['srb_sep']]['h'] / 1e3 - 52) / 6.0)
        if FLUX_REF:
            terms.append(math.log(max(flux(st[ev['fair']]), 1e-3) / FLUX_REF) / 0.35)
        terms.append((st[ev['beco']]['gamma'] - 16.0) / 6.0)
    elif fam in ('VC4S', 'VC6L'):
        terms.append((st[ev['srb_sep']]['h'] / 1e3 - 45) / 8.0)
        if m['id'] == 'LV-01':  # under-performing booster: staging low and slow (ULA statements)
            terms.append((st[ev['beco']]['gamma'] - 10.0) / 5.0)
            terms.append((st[ev['beco']]['h'] / 1e3 - 135) / 15.0)
        else:
            terms.append((st[ev['beco']]['gamma'] - 14.0) / 5.0)
            terms.append((st[ev['beco']]['h'] / 1e3 - 160) / 25.0)
    elif fam == 'H3_24W':
        for t, h, vv in [(116, 65, 2000), (175, 127, 2700), (292, 216, 5700)]:
            terms += [(st[t]['h'] / 1e3 - h) / 3.0, (st[t]['v_in'] - vv) / 100.0]
    return terms


def fit_mission(m):
    veh, fkey, stage_t = build_vehicle(m)
    ev = m['ev']
    tw = sorted(set([x for k, x in ev.items() if k not in ('end',)] + ([116] if m['veh'] == 'H3_24W' else [])))
    t_stop = min(max(tw) + 2, stage_t + 5) if m['veh'] != 'H3_24W' else 300

    def run(p):
        vv, _, _ = build_vehicle(m)
        tr, st, q = simulate(vv, dict(kick=p[0], bias=p[1], T=p[2]), t_stop, dt=0.5, events_extra=[t for t in tw if t <= t_stop])
        return tr, st, q

    def obj(p):
        if p[2] < 60 or p[0] < 0.3 or p[0] > 30:
            return 1e6
        try:
            tr, st, q = run(p)
            terms = objective_terms(m, st, stage_t)
        except Exception as e:
            # crashed / did not reach an event: graded penalty on the last altitude reached
            try:
                return 1e5 + 1e3 * len(tw) - 10 * len(st)
            except Exception:
                return 1e6
        reg = ((p[2] - 300) / 400) ** 2 + (p[1] / 25) ** 2
        return sum(t * t for t in terms) + reg

    best = None
    for k in [0.8, 1.5, 2.5, 4, 7, 10, 13]:
        for b in [-5, 5, 15]:
            for T in [200, 400]:
                o = obj([k, b, T])
                if best is None or o < best[0]:
                    best = (o, [k, b, T])
    res = minimize(obj, best[1], method='Nelder-Mead', options=dict(maxiter=160, xatol=0.05, fatol=0.005))
    return res.x, res.fun, veh, fkey


def ellipse_from_points(pts, lat0, lon0):
    """pts: list of (lat,lon). Return center, semi-axes (km, 3-sigma) and orientation (deg from north)."""
    P = np.array(pts)
    la = np.radians(P[:, 0]); lo = np.radians(P[:, 1])
    clat, clon = np.degrees(np.mean(la)), np.degrees(np.mean(lo))
    x = (P[:, 1] - clon) * 111.32 * math.cos(math.radians(clat))  # east km
    y = (P[:, 0] - clat) * 110.57  # north km
    C = np.cov(np.vstack([x, y]))
    w, V = np.linalg.eigh(C)
    i = np.argmax(w)
    ang = math.degrees(math.atan2(V[0, i], V[1, i])) % 180
    return dict(lat=float(clat), lon=float(clon), a=float(3 * math.sqrt(max(w[i], 1e-6))),
                b=float(3 * math.sqrt(max(w[1 - i], 1e-6))), az=float(ang))


def perturb(state, nplane, dh, dvf, dgam):
    r, v = state['r'].copy(), state['v'].copy()
    up = r / np.linalg.norm(r)
    r = r + up * dh
    # rotate velocity about plane normal by dgam (radians) and scale
    k = nplane
    vv = v * math.cos(dgam) + np.cross(k, v) * math.sin(dgam) + k * np.dot(k, v) * (1 - math.cos(dgam))
    return r, vv * (1 + dvf)


def process(m, n_mc=120):
    p, fval, veh, fkey = fit_mission(m)
    ev = m['ev']
    vv, _, stage_t = build_vehicle(m)
    t_end = ev['end']
    tr, st, q = simulate(vv, dict(kick=p[0], bias=p[1], T=p[2]), t_end, dt=0.5,
                         events_extra=sorted(set([x for k, x in ev.items() if k != 'end'])),
                         upper_target_alt=m.get('target_alt'), record_dt=4.0)
    fs = st[ev['fair']]
    s = SITES[m['site']]
    # fairing halves
    fm, fd, fl = FAIRINGS[fkey]
    half = fm / 2
    beta = half / (1.2 * 0.5 * fd * fl)
    r0 = fs['r']; up = r0 / np.linalg.norm(r0)
    vdir = fs['v'] / np.linalg.norm(fs['v'])
    nplane = np.cross(up, vdir); nplane /= np.linalg.norm(nplane)
    halves = []
    for sgn, nm in [(+1, 'Half A (port)'), (-1, 'Half B (starboard)')]:
        vsep = fs['v'] + sgn * 3.0 * nplane  # ~3 m/s lateral opening impulse
        (lat, lon), timp, path = ballistic(fs['r'], vsep, fs['t'], beta)
        halves.append(dict(name=nm, lat=lat, lon=lon, t_impact=timp, path=[[round(a, 1), round(b, 4), round(c, 4), round(d / 1e3, 2)] for a, b, c, d in path]))
    # Monte-Carlo dispersion
    conf = m['conf']
    sig = dict(high=(3e3, 0.015, 1.5), medium=(8e3, 0.03, 3.0), low=(15e3, 0.05, 4.0))[conf]
    if m['status'] == 'FAILURE':
        sig = (25e3, 0.10, 6.0)
    pts = []
    t0 = time.time()
    for i in range(n_mc):
        dh = RNG.normal(0, sig[0] / 2)  # sig given as ~2-sigma bounds
        dvf = RNG.normal(0, sig[1] / 2)
        dg = math.radians(RNG.normal(0, sig[2] / 2))
        b = beta * math.exp(RNG.normal(0, 0.35))
        sgn = 1 if i % 2 == 0 else -1
        lat_dv = sgn * abs(RNG.normal(3.0, 1.5)) + RNG.normal(0, 1.0)
        rr, vv2 = perturb(fs, nplane, dh, dvf, dg)
        vv2 = vv2 + lat_dv * nplane
        wind = (RNG.normal(5, 12), RNG.normal(0, 10))
        (la, lo), _, _ = ballistic(rr, vv2, fs['t'], b, wind=wind, dt=2.0, rec_dt=1e9)
        pts.append((la, lo))
    ell = ellipse_from_points(pts, s['lat'], s['lon'])
    # summary numbers
    flat, flon, _ = ecef2geod(eci2ecef(fs['r'], fs['t']))
    centre = ((halves[0]['lat'] + halves[1]['lat']) / 2, (halves[0]['lon'] + halves[1]['lon']) / 2)
    apo = max(max(pt[3] for pt in h['path']) for h in halves)
    out = dict(
        params=[round(float(x), 3) for x in p], fit_cost=round(float(fval), 3), az=round(veh['az'], 2),
        traj=[[a, round(b, 4), round(c, 4), round(d / 1e3, 2), round(e / 1e3, 3), round(f / 1e3, 3)] for a, b, c, d, e, f in tr],
        events={k: dict(t=x, h=round(st[x]['h'] / 1e3, 1), v_in=round(st[x]['v_in'] / 1e3, 3),
                        v_rel=round(st[x]['v_rel'] / 1e3, 3), gamma=round(st[x]['gamma'], 1))
                for k, x in ev.items() if k != 'end' and x in st},
        fair=dict(t=ev['fair'], h=round(fs['h'] / 1e3, 1), v_in=round(fs['v_in'] / 1e3, 3), v_rel=round(fs['v_rel'] / 1e3, 3),
                  gamma=round(fs['gamma'], 1), lat=round(flat, 4), lon=round(flon, 4),
                  downrange=round(gc_dist(s['lat'], s['lon'], flat, flon)), flux=round(flux(fs), 1),
                  mass=fm, half_mass=half, beta=round(beta, 1), dia=fd, length=fl),
        halves=halves,
        splash=dict(lat=round(centre[0], 4), lon=round(centre[1], 4), range=round(gc_dist(s['lat'], s['lon'], *centre)),
                    bearing=round(bearing(s['lat'], s['lon'], *centre), 1),
                    sep_between=round(gc_dist(halves[0]['lat'], halves[0]['lon'], halves[1]['lat'], halves[1]['lon']), 1),
                    fall_time=round((halves[0]['t_impact'] + halves[1]['t_impact']) / 2 - ev['fair']),
                    apogee=round(apo, 1)),
        ellipse={k: round(v, 3) for k, v in ell.items()}, mc_n=n_mc,
    )
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--out=')]
    outs = [a for a in sys.argv[1:] if a.startswith('--out=')]
    OUT = outs[0][6:] if outs else 'results.json'
    only = args if args else None
    results = {}
    # 1) calibrate the aerothermal-flux criterion on VA264 (official 110 km at fairing jettison)
    m264 = [m for m in M if m['id'] == 'VA264'][0]
    p, f, veh, fk = fit_mission(m264)
    vv, _, _ = build_vehicle(m264)
    tr, st, q = simulate(vv, dict(kick=p[0], bias=p[1], T=p[2]), 215, dt=0.5, events_extra=[212])
    FLUX_REF = flux(st[212])
    print('FLUX_REF (VA264 @ fairing, W/m2):', round(FLUX_REF, 1), 'v_rel', round(st[212]['v_rel']))
    import builtins
    for m in M:
        if only and m['id'] not in only:
            continue
        t0 = time.time()
        globals()['FLUX_REF'] = FLUX_REF
        res = process(m, n_mc=80)
        results[m['id']] = res
        fr = res['fair']; sp = res['splash']
        print(f"{m['id']:9s} fit={res['fit_cost']:7.2f} fair t={fr['t']} h={fr['h']} v_rel={fr['v_rel']} g={fr['gamma']} "
              f"-> splash {sp['lat']:.2f},{sp['lon']:.2f} r={sp['range']} km brg={sp['bearing']} ell={res['ellipse']['a']:.0f}x{res['ellipse']['b']:.0f} km  ({time.time()-t0:.0f}s)", flush=True)
        json.dump(results, open(OUT, 'w'))
    json.dump(dict(flux_ref=FLUX_REF), open('flux_ref.json', 'w'))
