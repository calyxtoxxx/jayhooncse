"""Structured, voluminous dark hair: fitted cap + layered original sculpted locks."""
from __future__ import annotations
import math, random
from mathutils import Vector
from build_core import MB, V, PI, gauss, smooth, lerp, catmull, resample_polyline
from skeleton import w_neck

HAIR_C = Vector((0.0, 0.012, 1.668))


def hair_lock(mb, ctrl, widths, thicks, sides=8, samples=18, grooves=3, groove_amt=0.085,
              center=HAIR_C, twist=0.0, part="hair", mat="hair"):
    cps = catmull(ctrl, 8)
    pts = resample_polyline(cps, samples)
    n = len(pts)
    if isinstance(widths, (int, float)):
        widths = [widths] * len(ctrl)
    if isinstance(thicks, (int, float)):
        thicks = [thicks] * len(ctrl)
    rows = []
    for i, p in enumerate(pts):
        s = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        r = p - center
        v = r - t * r.dot(t)
        if v.length < 1e-5:
            v = Vector((0, 0, 1))
        v.normalize()
        u = v.cross(t).normalized()
        # control-point widths/thicknesses sampled by arclength approximation
        q = s * (len(widths) - 1)
        k = min(int(q), len(widths) - 2)
        ft = q - k
        w = lerp(widths[k], widths[k + 1], ft) if len(widths) > 1 else widths[0]
        th = lerp(thicks[k], thicks[k + 1], ft) if len(thicks) > 1 else thicks[0]
        prof = 0.10 + 0.90 * (math.sin(PI * s) ** 0.42)
        # keep the root a little fuller, tips much finer
        if s > 0.72:
            prof *= (1.0 - 0.35 * ((s - 0.72) / 0.28) ** 1.4)
        row = []
        for j in range(sides):
            a = 2 * PI * j / sides
            g = 1.0 + groove_amt * math.cos(grooves * a + twist * s) + 0.035 * math.cos(2 * a + 0.5)
            row.append(p + u * (w * prof * g * math.cos(a)) + v * (th * prof * g * math.sin(a)))
        rows.append(row)
    mb.grid(rows, mat, part, "head", u_tiles=1.0, v_len=0.105, cap_start=True, cap_end=True)


def build_hair(M):
    mb = MB("Sunghoon_Hair")
    # ---- fitted scalp shell with tailored hairline ------------------------------
    nc, nr = 120, 22
    rows = []
    for i in range(nr + 1):
        s = i / nr
        row = []
        for j in range(nc):
            th = 2 * PI * j / nc
            front = max(0.0, -math.sin(th))
            back = max(0.0, math.sin(th))
            side = max(0.0, 1.0 - front - back)
            # forehead hairline high, temples lower, nape lowest
            phimin = 0.41 * front - 0.235 * side - 0.90 * back
            # off-centre parting slightly opens the hairline (x ~ -0.038)
            xbase = 0.084 * math.cos(th)
            phimin += 0.075 * gauss(xbase, -0.040, 0.020) * front ** 2
            phimin += 0.035 * math.sin(4 * th) * back
            phi = lerp(phimin, PI / 2 - 0.015, s ** 0.92)
            rx, ry, rz = 0.0845, 0.103, 0.148
            u = math.cos(phi)
            x = rx * u * math.cos(th)
            y = 0.010 + ry * u * math.sin(th)
            z = 1.668 + rz * math.sin(phi) + 0.012 * front * s + 0.010 * back * s * (1 - s)
            # crown lifts and sweeps toward character's left in the quiff region
            z += 0.018 * s ** 2 * (0.5 + 0.5 * math.cos(th - 0.9)) * (0.5 + 0.5 * front)
            x += 0.012 * s * s * (0.6 + 0.4 * math.cos(th + 0.6))
            row.append(Vector((x, y, z)))
        rows.append(row)
    mb.grid(rows, "hair", "hair_cap", "head", u_tiles=3.0, v_len=0.16, cap_start=False, cap_end=True)

    # ---- quiff: layered, swept wave locks from the off-centre part --------------
    # large outer wave (visible silhouette)
    hair_lock(mb, [(-.066,-.056,1.770),(-.038,-.084,1.812),(.003,-.097,1.858),(.048,-.079,1.885),(.086,-.048,1.871),(.098,-.018,1.828),(.091,.002,1.795)],
              [.022,.036,.042,.041,.034,.025,.007], [.010,.017,.021,.021,.017,.013,.004], samples=24, groove_amt=.10)
    # parallel wave slightly behind
    hair_lock(mb, [(-.078,-.044,1.768),(-.047,-.073,1.806),(-.008,-.087,1.849),(.039,-.071,1.877),(.080,-.038,1.858),(.097,-.008,1.815),(.090,.012,1.786)],
              [.020,.032,.038,.038,.031,.022,.006], [.010,.016,.019,.019,.016,.011,.004], samples=24)
    # lower sweep wave creating volume above the forehead
    hair_lock(mb, [(-.083,-.065,1.754),(-.046,-.091,1.787),(-.004,-.103,1.819),(.040,-.089,1.845),(.076,-.056,1.837),(.093,-.025,1.802),(.090,-.006,1.775)],
              [.019,.030,.036,.035,.030,.021,.006], [.009,.014,.017,.017,.014,.010,.004], samples=22)
    # shorter crown wave (left-of-part to centre)
    hair_lock(mb, [(-.070,-.072,1.760),(-.060,-.101,1.794),(-.035,-.114,1.830),(-.004,-.110,1.862),(.024,-.086,1.876),(.042,-.060,1.861)],
              [.017,.026,.031,.031,.025,.010], [.008,.012,.015,.015,.012,.005], samples=20)
    # lowest soft fringe sweeping across the forehead toward the left temple
    hair_lock(mb, [(-.062,-.090,1.746),(-.034,-.106,1.770),(-.002,-.119,1.793),(.036,-.117,1.803),(.072,-.097,1.788),(.096,-.071,1.755),(.100,-.059,1.736)],
              [.014,.022,.026,.026,.022,.014,.0035], [.006,.010,.012,.012,.010,.007,.0025], samples=22, grooves=4)
    # wispy inner fringe layer
    hair_lock(mb, [(-.050,-.097,1.741),(-.021,-.111,1.762),(.012,-.121,1.776),(.048,-.112,1.774),(.073,-.096,1.753)],
              [.012,.019,.022,.018,.006], [.005,.008,.009,.008,.003], samples=18, grooves=4)
    hair_lock(mb, [(-.040,-.098,1.742),(-.012,-.113,1.754),(.022,-.119,1.760),(.051,-.108,1.752),(.064,-.096,1.738)],
              [.010,.016,.018,.014,.004], [.0045,.007,.008,.006,.0025], samples=17, grooves=3)
    # asymmetric comma fringe: one longer sweep toward the lifted outer eye, one short flick
    hair_lock(mb, [(-.050,-.096,1.744),(-.022,-.111,1.762),(.010,-.119,1.770),(.042,-.114,1.758),(.066,-.102,1.733),(.078,-.086,1.709)],
              [.013,.023,.026,.022,.015,.0035], [.006,.009,.010,.009,.007,.0023], samples=21, grooves=4)
    hair_lock(mb, [(-.060,-.086,1.746),(-.073,-.096,1.742),(-.083,-.092,1.728),(-.086,-.084,1.713)],
              [.008,.016,.013,.003], [.004,.007,.006,.002], samples=16, grooves=3)
    # second photogenic front lock, distinct irregular S curve
    hair_lock(mb, [(-.055,-.079,1.756),(-.022,-.104,1.784),(.010,-.116,1.821),(.048,-.102,1.842),(.081,-.072,1.825),(.091,-.050,1.793)],
              [.014,.024,.028,.026,.020,.005], [.007,.011,.013,.012,.009,.0035], samples=20, grooves=4)

    # ---- shorter side of the part (character's right, x<0) ----------------------
    hair_lock(mb, [(-.058,-.085,1.750),(-.072,-.096,1.771),(-.083,-.091,1.749),(-.090,-.081,1.713),(-.089,-.070,1.683)],
              [.018,.026,.023,.017,.004], [.008,.012,.011,.008,.003], samples=20, grooves=4)
    hair_lock(mb, [(-.068,-.065,1.769),(-.077,-.077,1.795),(-.087,-.061,1.773),(-.093,-.048,1.738),(-.092,-.040,1.698)],
              [.016,.024,.022,.016,.004], [.008,.011,.010,.008,.003], samples=20, grooves=4)
    hair_lock(mb, [(-.075,-.082,1.742),(-.081,-.096,1.752),(-.087,-.094,1.735),(-.089,-.087,1.714)],
              [.012,.018,.014,.004], [.006,.008,.007,.0025], samples=15, grooves=3)
    hair_lock(mb, [(-.080,-.070,1.748),(-.088,-.078,1.706),(-.091,-.063,1.670),(-.086,-.051,1.646)],
              [.012,.017,.014,.004], [.006,.009,.008,.003], samples=17, grooves=3)

    # ---- side curtains, mirrored with hand-varied shapes -------------------------
    for s, sign in ((1, 1), (-1, -1)):
        # outer long curtain lock from crown across temple, ending in a point before the jaw
        c = [(sign*.012,.000,1.801),(sign*.060,-.020,1.797),(sign*.087,-.023,1.756),(sign*.095,-.018,1.702),(sign*.092,-.020,1.645),(sign*.080,-.024,1.602),(sign*.068,-.020,1.586)]
        hair_lock(mb, c, [.020,.028,.029,.027,.023,.014,.004], [.009,.013,.014,.013,.011,.007,.003], samples=23, grooves=4)
        # second side lock, a little behind ear
        c = [(sign*.020,.008,1.804),(sign*.068,.003,1.780),(sign*.091,.004,1.732),(sign*.093,.004,1.678),(sign*.086,-.002,1.625),(sign*.073,-.002,1.596)]
        hair_lock(mb, c, [.017,.025,.026,.024,.019,.0035], [.008,.012,.012,.011,.009,.003], samples=22, grooves=3)
        # sideburn wisp in front of ear
        c = [(sign*.070,-.030,1.730),(sign*.084,-.032,1.706),(sign*.088,-.028,1.675),(sign*.083,-.028,1.645),(sign*.077,-.027,1.628)]
        hair_lock(mb, c, [.010,.015,.014,.010,.0025], [.005,.007,.006,.005,.002], samples=17, grooves=3)
        # lock tucked behind ear sweeping to nape
        c = [(sign*.040,.036,1.790),(sign*.080,.040,1.748),(sign*.096,.040,1.694),(sign*.094,.038,1.638),(sign*.084,.031,1.590),(sign*.070,.022,1.560)]
        hair_lock(mb, c, [.017,.025,.026,.023,.017,.0035], [.008,.011,.012,.011,.008,.003], samples=22, grooves=4)
        # an extra flicked end at the nape
        c = [(sign*.058,.070,1.690),(sign*.087,.076,1.648),(sign*.085,.086,1.604),(sign*.068,.090,1.575),(sign*.052,.084,1.562)]
        hair_lock(mb, c, [.014,.021,.019,.013,.003], [.007,.010,.009,.006,.0025], samples=18, grooves=3)

    # ---- crown-to-back flowing locks --------------------------------------------
    for k, (x0, xm, x1, ztip) in enumerate([(-.048,-.010,.010,1.602),(-.022,.018,.035,1.585),(.006,.040,.058,1.575),(.030,.062,.075,1.598)]):
        c = [(x0,-.060,1.796),(x0*.65+xm*.35,-.018,1.835),(xm,.030,1.840),(xm*1.15,.073,1.804),(x1*1.15,.101,1.745),(x1*1.05,.106,1.684),(x1*.98,.086,ztip)]
        hair_lock(mb, c, [.018,.028,.032,.031,.027,.021,.004], [.009,.013,.015,.014,.012,.009,.003], samples=24, grooves=4)
    # top diagonal ridge locks echoing the asymmetric quiff sweep
    hair_lock(mb, [(-.060,-.020,1.789),(-.028,.008,1.828),(.010,.010,1.850),(.047,.014,1.842),(.078,.028,1.798)],
              [.018,.028,.030,.025,.006], [.008,.012,.013,.011,.003], samples=20)
    hair_lock(mb, [(-.046,.024,1.795),(-.020,.050,1.811),(.012,.070,1.804),(.042,.082,1.765),(.060,.090,1.711)],
              [.018,.026,.026,.020,.005], [.008,.011,.011,.009,.003], samples=20, grooves=3)

    # ---- nape: feathered layered ends framing the neck --------------------------
    for k, x in enumerate([-.064,-.044,-.022,.000,.024,.046,.065]):
        ztip = 1.552 + 0.012 * math.cos(k * 1.6)
        c = [(x*.80,.078,1.684),(x,.102,1.646),(x*1.06,.105,1.606),(x*1.02,.091,ztip),(x*.95,.078,ztip-.012)]
        hair_lock(mb, c, [.012,.022,.022,.015,.003], [.006,.010,.010,.007,.0025], samples=18, grooves=3)

    # ---- fine flyaway accents for a fashion-editorial finish ---------------------
    hair_lock(mb, [(-.030,-.084,1.801),(-.010,-.101,1.836),(.018,-.108,1.872),(.050,-.094,1.897),(.076,-.070,1.889)],
              [.007,.012,.013,.009,.002], [.004,.006,.006,.005,.002], samples=19, grooves=3)
    hair_lock(mb, [(.010,-.060,1.802),(.050,-.068,1.834),(.084,-.056,1.860),(.107,-.032,1.860),(.116,-.012,1.835)],
              [.008,.013,.013,.009,.002], [.004,.006,.006,.004,.002], samples=19, grooves=3)
    hair_lock(mb, [(.080,-.040,1.770),(.099,-.030,1.742),(.109,-.018,1.714),(.110,-.010,1.692)],
              [.006,.009,.007,.002], [.003,.004,.004,.0015], samples=14, grooves=3)
    hair_lock(mb, [(-.060,-.082,1.774),(-.081,-.094,1.790),(-.099,-.084,1.780),(-.108,-.069,1.760)],
              [.006,.010,.008,.002], [.003,.005,.004,.0015], samples=15, grooves=3)
    hair_lock(mb, [(.038,.070,1.785),(.065,.092,1.768),(.080,.108,1.744),(.083,.116,1.718)],
              [.008,.012,.009,.002], [.004,.006,.005,.002], samples=16, grooves=3)
    hair_lock(mb, [(-.030,.070,1.790),(-.050,.095,1.769),(-.058,.111,1.744),(-.060,.120,1.716)],
              [.008,.012,.009,.002], [.004,.006,.005,.002], samples=16, grooves=3)
    return mb
