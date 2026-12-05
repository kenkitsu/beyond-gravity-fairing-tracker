"""
Ascent reconstruction + payload-fairing ballistic descent model.

- 3-DOF point-mass ascent in an Earth-centred inertial frame (ECI aligned with ECEF at T0)
- WGS-84 Earth, J2 gravity, US-1976 standard atmosphere (piecewise exponential), rotating atmosphere
- Stages/boosters defined by propellant, burn window and Isp (vac/SL) -> thrust follows from mass flow
- Steering: vertical rise -> pitch kick -> gravity turn -> linear-tangent pitch law (3 tunable params
  fitted per flight to the officially published altitudes / velocities)
- Fairing halves: ballistic propagation from the jettison state with drag (tumbling half-shell),
  +/- lateral separation impulse, Monte-Carlo dispersion (ballistic coefficient, timing, state errors,
  low-altitude winds) -> nominal impact points + 3-sigma ellipse.
"""
import math, json
import numpy as np

MU = 398600.4418e9
RE = 6378137.0
F_WGS = 1 / 298.257223563
E2 = F_WGS * (2 - F_WGS)
J2 = 1.08262668e-3
OMEGA = 7.2921159e-5
G0 = 9.80665

# ---------------- atmosphere (US-1976, piecewise exponential, Vallado table) -------------
_ATM = [  # h0 km, rho0 kg/m3, H km
    (0, 1.225, 7.249), (25, 3.899e-2, 6.349), (30, 1.774e-2, 6.682), (40, 3.972e-3, 7.554),
    (50, 1.057e-3, 8.382), (60, 3.206e-4, 7.714), (70, 8.770e-5, 6.549), (80, 1.905e-5, 5.799),
    (90, 3.396e-6, 5.382), (100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
    (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523), (180, 5.464e-10, 29.740),
    (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546), (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298),
    (400, 3.725e-12, 58.515), (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
    (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64), (900, 5.245e-15, 181.05), (1000, 3.019e-15, 268.0)]


def rho(h_m):
    h = h_m / 1000.0
    if h < 0: h = 0
    if h > 1000: return 0.0
    for i in range(len(_ATM) - 1, -1, -1):
        if h >= _ATM[i][0]:
            h0, r0, H = _ATM[i]
            return r0 * math.exp(-(h - h0) / H)
    return 1.225


def pres_ratio(h_m):  # p/p0 approx
    return math.exp(-max(h_m, 0) / 7200.0)


def sound(h_m):
    h = h_m / 1000
    T = 288.15 - 6.5 * h if h < 11 else (216.65 if h < 20 else 216.65 + (h - 20))
    T = min(max(T, 186.0), 290.0)
    return math.sqrt(1.4 * 287.05 * T)


# ---------------- geodesy --------------------------------------------------------------
def geod2ecef(lat, lon, h=0.0):
    la, lo = math.radians(lat), math.radians(lon)
    N = RE / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([(N + h) * math.cos(la) * math.cos(lo), (N + h) * math.cos(la) * math.sin(lo),
                     (N * (1 - E2) + h) * math.sin(la)])


def ecef2geod(r):
    x, y, z = r
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - E2))
    for _ in range(5):
        N = RE / math.sqrt(1 - E2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - N
        lat = math.atan2(z, p * (1 - E2 * N / (N + h)))
    N = RE / math.sqrt(1 - E2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - N
    return math.degrees(lat), math.degrees(lon), h


def eci2ecef(r, t):
    a = OMEGA * t
    c, s = math.cos(a), math.sin(a)
    return np.array([c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2]])


def altitude(r, t):
    return ecef2geod(eci2ecef(r, t))[2]


def gravity(r):
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    k = 1.5 * J2 * (RE / rn) ** 2
    zr2 = (z / rn) ** 2
    f = -MU / rn ** 3
    return np.array([f * x * (1 + k * (1 - 5 * zr2)), f * y * (1 + k * (1 - 5 * zr2)),
                     f * z * (1 + k * (3 - 5 * zr2))])


def gc_dist(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1, math.sqrt(a)))


def bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


# ---------------- vehicle model ----------------------------------------------------------
class Element:
    """A mass element: dry + propellant, optional motor burning on [t_on, t_off], dropped at t_drop."""

    def __init__(self, name, dry, prop=0.0, t_on=None, t_off=None, isp_vac=300, isp_sl=None,
                 t_drop=1e9, n=1, profile=None, throttle_fn=None):
        self.name, self.n = name, n
        self.dry, self.prop = dry * n, prop * n
        self.t_on, self.t_off, self.t_drop = t_on, t_off, t_drop
        self.isp_vac, self.isp_sl = isp_vac, isp_sl if isp_sl is not None else isp_vac
        self.profile = profile  # thrust shape multiplier f(tau in 0..1), normalised to mean 1
        self.throttle_fn = throttle_fn
        self.mdot_nom = prop * n / (t_off - t_on) if t_on is not None and prop > 0 else 0.0


def simulate(veh, steer, t_end, dt=0.5, events_extra=None, stop_alt_neg=True, record_dt=2.0,
             upper_target_alt=None):
    """Integrate ascent. veh: dict with lat, lon, az (inertial pitch-plane azimuth deg), elements,
    cd, area. steer: dict(kick, bias, T). Returns trajectory list and states at requested times."""
    lat0, lon0 = veh['lat'], veh['lon']
    r = geod2ecef(lat0, lon0, veh.get('h0', 10.0))
    v = np.cross([0, 0, OMEGA], r)
    up0 = r / np.linalg.norm(r)
    north0 = np.array([0, 0, 1.0]) - up0 * up0[2]
    north0 /= np.linalg.norm(north0)
    east0 = np.cross(north0, up0)
    az = math.radians(veh['az'])
    d0 = math.cos(az) * north0 + math.sin(az) * east0
    nplane = np.cross(up0, d0)
    nplane /= np.linalg.norm(nplane)
    els = veh['elements']
    prop_left = {id(e): e.prop for e in els}
    t = 0.0
    traj = []
    want = sorted(set(events_extra or []))
    states = {}
    last_rec = -1e9
    kick, bias, T = steer['kick'], steer['bias'], steer['T']
    t_vert, t_kick = veh.get('t_vert', 8.0), veh.get('t_kickdur', 10.0)
    t_gt_end = veh.get('t_gt_end', 120.0)
    gamma_gt_end = None
    coast = [False]
    q_max = 0
    while t <= t_end:
        h = altitude(r, t)
        rn = np.linalg.norm(r)
        up = r / rn
        hor = np.cross(nplane, up)
        hor /= np.linalg.norm(hor)
        vatm = np.cross([0, 0, OMEGA], r)
        vrel = v - vatm
        vr = np.linalg.norm(vrel)
        # mass & thrust
        m = 0.0
        F = 0.0
        for e in els:
            if t < e.t_drop:
                m += e.dry + prop_left[id(e)]
                if e.t_on is not None and e.t_on <= t < e.t_off and prop_left[id(e)] > 0:
                    tau = (t - e.t_on) / (e.t_off - e.t_on)
                    shape = e.profile(tau) if e.profile else 1.0
                    thr = e.throttle_fn(t) if e.throttle_fn else 1.0
                    md = e.mdot_nom * shape * thr
                    isp = e.isp_vac - (e.isp_vac - e.isp_sl) * pres_ratio(h)
                    F += md * isp * G0
        # steering
        if t < t_vert:
            u = up
        elif t < t_vert + t_kick:
            th = math.radians(kick) * (t - t_vert) / t_kick
            u = math.cos(th) * up + math.sin(th) * hor
        elif t < t_gt_end:
            vv = vrel - np.dot(vrel, nplane) * nplane
            u = vv / np.linalg.norm(vv)
            if np.dot(u, up) > math.cos(math.radians(kick)):
                th = math.radians(kick)
                u = math.cos(th) * up + math.sin(th) * hor
        else:
            if gamma_gt_end is None:
                vv = vrel - np.dot(vrel, nplane) * nplane
                gamma_gt_end = math.asin(np.dot(vv / np.linalg.norm(vv), up))
                g0p = gamma_gt_end + math.radians(bias)
                tan0 = math.tan(max(min(g0p, 1.45), -0.5))
            frac = (t - t_gt_end) / T
            if upper_target_alt is not None and t > veh.get('t_upper', 1e9) and coast[0]:
                F = 0.0
                th_h = 0.0
            elif upper_target_alt is not None and t > veh.get('t_upper', 1e9):
                # simple altitude-hold guidance for upper stage
                vrad = np.dot(v, up)
                hdes = upper_target_alt
                vdes = (hdes - h) / 150.0
                acc = F / m if m > 0 else 0
                g = MU / rn ** 2 - np.dot(np.cross(v, up), np.cross(v, up)) / rn  # centrifugal relief
                s = ((vdes - vrad) / 40.0 + g) / max(acc, 1e-3)
                s = max(min(s, 0.95), -0.6)
                th_h = math.asin(s)
                if np.linalg.norm(v) >= math.sqrt(MU / rn) * veh.get('v_cut', 1.0) and h > hdes - 40e3:
                    coast[0] = True
            else:
                th_h = math.atan(tan0 * max(1 - frac, -0.3))
            u = math.cos(th_h) * hor + math.sin(th_h) * up
        # aero drag on stack
        dens = rho(h)
        qd = 0.5 * dens * vr * vr
        q_max = max(q_max, qd)
        mach = vr / sound(h)
        cd = veh['cd'] * (1.6 if 0.9 < mach < 1.4 else (1.2 if mach >= 1.4 and mach < 3 else 1.0))
        ad = -qd * cd * veh['area'] / m * (vrel / vr) if vr > 1 and h < 120e3 else 0
        a = gravity(r) + u * (F / m) + ad
        # record
        if t - last_rec >= record_dt - 1e-9:
            last_rec = t
            lat, lon, hh = ecef2geod(eci2ecef(r, t))
            traj.append((round(t, 1), lat, lon, hh, np.linalg.norm(v), vr))
        for tw in list(want):
            if t >= tw - 1e-9:
                vv = vrel
                gam = math.degrees(math.asin(np.dot(vv / max(vr, 1e-6), up)))
                states[tw] = dict(t=t, r=r.copy(), v=v.copy(), h=h, v_in=float(np.linalg.norm(v)), v_rel=vr,
                                  gamma=gam, m=m)
                want.remove(tw)
        # integrate (semi-implicit RK2 for simplicity, dt small)
        dm = 0
        for e in els:
            if t < e.t_drop and e.t_on is not None and e.t_on <= t < e.t_off and prop_left[id(e)] > 0:
                tau = (t - e.t_on) / (e.t_off - e.t_on)
                shape = e.profile(tau) if e.profile else 1.0
                thr = e.throttle_fn(t) if e.throttle_fn else 1.0
                prop_left[id(e)] = max(0.0, prop_left[id(e)] - e.mdot_nom * shape * thr * dt)
        rm = r + v * dt / 2
        vm = v + a * dt / 2
        # midpoint acceleration (gravity + thrust + drag, thrust held)
        hm = altitude(rm, t + dt / 2)
        vatm_m = np.cross([0, 0, OMEGA], rm)
        vrel_m = vm - vatm_m
        vrm = np.linalg.norm(vrel_m)
        dens_m = rho(hm)
        adm = -0.5 * dens_m * vrm * vrel_m * cd * veh['area'] / m if hm < 120e3 else 0
        am = gravity(rm) + u * (F / m) + adm
        r = r + vm * dt
        v = v + am * dt
        t += dt
        if stop_alt_neg and h < -100 and t > 30:
            break
    return traj, states, q_max


def ballistic(r, v, t0, beta, wind=(0.0, 0.0), dt=1.0, rec_dt=5.0):
    """Propagate a fairing half from inertial state until ground (RK4, adaptive step).
    beta = m/(Cd*A) kg/m^2. wind = (east, north) m/s applied below 20 km (doubled in 8-14 km jet layer)."""
    t = t0
    path = []
    last = -1e9
    def vatm_at(rr, hh):
        va = np.cross([0, 0, OMEGA], rr)
        if hh < 20e3 and (wind[0] or wind[1]):
            upv = rr / np.linalg.norm(rr)
            north = np.array([0, 0, 1.0]) - upv * upv[2]
            north /= np.linalg.norm(north)
            east = np.cross(north, upv)
            k = 2.0 if 8e3 < hh < 14e3 else 1.0
            va = va + k * (wind[0] * east + wind[1] * north)
        return va
    def acc(rr, vv):
        hh = altitude(rr, t)
        vre = vv - vatm_at(rr, hh)
        vrn = np.linalg.norm(vre)
        return gravity(rr) - 0.5 * rho(hh) * vrn * vre / beta
    while True:
        h = altitude(r, t)
        if t - last >= rec_dt:
            lat, lon, hh = ecef2geod(eci2ecef(r, t))
            path.append((round(t, 1), lat, lon, hh))
            last = t
        if h <= 0:
            break
        vrel = v - vatm_at(r, h)
        vr = np.linalg.norm(vrel)
        ad = 0.5 * rho(h) * vr * vr / beta
        base = 4.0 if h > 150e3 else dt
        step = max(0.05, min(base, 0.25 * vr / max(ad, 1e-9)))
        # do not overshoot the ground by much
        vrad = np.dot(v, r / np.linalg.norm(r))
        if vrad < 0 and h < 2000:
            step = max(0.05, min(step, 0.5 * h / -vrad))
        k1v = acc(r, v); k1r = v
        k2v = acc(r + k1r * step / 2, v + k1v * step / 2); k2r = v + k1v * step / 2
        k3v = acc(r + k2r * step / 2, v + k2v * step / 2); k3r = v + k2v * step / 2
        k4v = acc(r + k3r * step, v + k3v * step); k4r = v + k3v * step
        r = r + step / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
        v = v + step / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        t += step
        if t - t0 > 6000:
            break
    lat, lon, hh = ecef2geod(eci2ecef(r, t))
    path.append((round(t, 1), lat, lon, 0.0))
    return (lat, lon), t, path
