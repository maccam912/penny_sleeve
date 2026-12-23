from kit import *


def m00():
    foil, board = mat("#c4c8ce", .35, .9, bump=.4, grain=30), mat("#e8b21c", .3, coat=.7)
    with at(0, 0, 0, rx=-10):
        slab(rrect(1.55, 2.25, .05, 0, 1.13), .03, board, .006)
        slab(rrect(1.45, .52, .04, 0, 1.92), .012, mat("#c01f2a", .3, coat=.6), .003, y=-.02)
        words("LUCKY  SEVENS", .30, mat("#ffe9a8", .3), 0, -.03, 1.97, .008, "BigShouldersDisplay-ExtraBold", wide=1.3)
        words("WIN  UP  TO  $77,777", .10, mat("#ffffff", .4), 0, -.03, 1.76, .004)
        slab(rrect(1.38, 1.30, .05, 0, .92), .012, mat("#1c7a54", .4), .003, y=-.02)
        rng = random.Random(3)
        for r in range(3):
            for c in range(3):
                x, z = (c - 1) * .44, 1.34 - r * .42
                if (r, c) in ((1, 2), (2, 0)):
                    slab(circle(.18, x, z, 40), .016, foil, .003, y=-.03)
                    words("$", .2, mat("#8f949b", .3, .9), x, -.042, z, .004)
                    continue
                slab(circle(.18, x, z, 40), .010, mat("#fbf6e6", .6), .002, y=-.028)
                words(("7", "$2", "7", "X", "$2", "", "", "7", "$2")[r * 3 + c], .24, mat("#c01f2a", .4), x, -.036, z, .003)
                for _ in range(9):
                    a = rng.random() * TAU
                    d = rng.uniform(.14, .19)
                    slab(circle(rng.uniform(.012, .034), x + d * math.cos(a), z + d * math.sin(a), 9), .012, foil, .002, y=-.031)
        words("NO. 0042", .08, mat("#5a3a0a", .5), .50, -.022, .10, .003)
    for _ in range(120):
        ball(rng.gauss(.2, .4), -.45 + rng.gauss(0, .16), .008, rng.uniform(.006, .020), foil)
    with at(.72, -.55, .30, rx=-14, rz=-24):
        slab(circle(.30, 0, 0, 60), .06, copper(), .012)
        ring(0, -.03, 0, .27, .012, copper(), rx=90)
        words("1", .34, copper(), 0, -.035, 0, .012)
    return {"turn": -18, "size": 2.15}


def m01():
    rng = random.Random(1)
    d = plastic("#141418", .18)
    lathe([(0, .05), (.70, .05), (.74, 0), (.80, .02), (1.0, .34), (1.08, .38), (1.09, .42), (1.04, .43), (.93, .36), (.72, .12), (0, .12)], d)
    kinds = [mat("#e0905c", .2, 1, wear=.4), mat("#b06a3c", .3, 1, wear=.5), mat("#8a5230", .35, 1, wear=.5), mat("#f0b080", .14, 1)]
    for i in range(46):
        r, a = .62 * rng.random() ** .6, rng.random() * TAU
        with at(r * math.cos(a), r * math.sin(a), .16 + (1 - r) * .34 * rng.random() + .06, rng.uniform(-26, 26), rng.uniform(-26, 26), rng.uniform(0, 360)):
            lathe([(0, 0), (.17, 0), (.18, .008), (.18, .032), (.165, .040), (.155, .032), (0, .032)], kinds[i % 4], sides=40)
            slab_ = kinds[(i + 1) % 4]
            for k in (-1, 1):
                box(.05 * k, 0, .03, .02, .14, .010, slab_, .003)
    with at(0, .55, .30, rx=-12):
        box(0, 0, 0, 1.62, .05, .98, mat("#f7f1e0", .5), .02)
        words("NEED A PENNY?", .24, mat("#b8261e", .4), 0, -.03, .74, .008, "BigShouldersDisplay-ExtraBold", wide=1.42)
        words("TAKE A PENNY.", .24, mat("#1c1c20", .4), 0, -.03, .50, .008, "BigShouldersDisplay-ExtraBold", wide=1.42)
    with at(-.86, -.62, .62, rx=70, rz=20):
        lathe([(0, 0), (.17, 0), (.18, .008), (.18, .032), (.165, .040), (.155, .032), (0, .032)], kinds[3], sides=60)
        box(0, 0, .03, .03, .15, .012, kinds[0], .003)
    return {"turn": -10, "size": 2.2}


def m02():
    g = mat("#157a48", .55, wear=.3, bump=.2, grain=40, second="#0f5a36", stretch=(1, 1, 1))
    side = [(0, 2.12), (.30, 1.68), (.17, 1.68), (.50, 1.22), (.30, 1.22), (.70, .66), (.14, .66), (.14, .40)]
    out = side + [(.30, .40), (.30, .16), (-.30, .16), (-.30, .40)] + [(-x, z) for x, z in side[::-1][:-1]]
    slab(out, .07, g, .02)
    inner = [(x * .86, (z - .95) * .90 + .95) for x, z in out]
    slab(inner, .02, mat("#2fae6c", .4, coat=.4), .006, y=-.034)
    words("FOREST*", .20, mat("#f4f6e6", .5), 0, -.05, .84, .008, "BigShouldersDisplay-ExtraBold", wide=.76)
    words("*ALLEGEDLY", .075, mat("#f4f6e6", .5), 0, -.05, .28, .004)
    ring(0, 0, 2.06, .05, .014, steel(), rx=90)
    c = mat("#f3e7c4", .7)
    tube([(0, 0, 2.08), (-.10, 0, 2.38), (-.04, .02, 2.68), (.0, 0, 2.74), (.05, -.02, 2.66), (.10, 0, 2.36), (0, 0, 2.08)], .012, c)
    return {"turn": -20, "lean": 7, "size": 2.35, "float": .14}


def flame(x, y, z, s=1):
    with at(x, y, z, s=s):
        lathe([(0, 0), (.10, .05), (.17, .18), (.15, .36), (.07, .58), (0, .80)], mat("#ff9a2a", .5, glow=7, glass=.4), smooth=True)
        lathe([(0, .06), (.06, .10), (.085, .20), (.06, .34), (0, .50)], neon("#fff2c0", 26), smooth=True)
        lathe([(0, .0), (.055, .03), (.07, .08), (.04, .13), (0, .14)], neon("#5a9cff", 8), smooth=True)


WOLF = [(-.36, -.62), (.40, -.62), (.38, -.30), (.28, .0), (.20, .16), (.30, .30), (.30, .42), (.26, .74), (.20, .86), (.12, .80), (.03, .56), (-.08, .50), (-.12, .44), (-.02, .40), (-.02, .36), (-.12, .34), (-.10, .26), (-.03, .18), (-.12, .0), (-.10, -.22), (-.20, -.12), (-.26, .02), (-.32, -.16), (-.40, -.32)]


def m03():
    s, k = steel("#c9cfd6", .16), mat("#0e1220", .2, .7, coat=1)
    box(0, 0, 0, .98, .36, 1.32, s, .06)
    with at(.0, 0, 0):
        slab(rrect(.84, 1.14, .04, 0, .66), .02, k, .006, y=-.18)
        disc(.10, .84, .30, .014, mat("#f2f4ff", .5, glow=.9), y=-.195, bevel=.004)
        slab([(x * .68 - .06, z * .62 + .52) for x, z in WOLF], .03, mat("#aeb9cc", .2, 1), .008, y=-.21)
    with at(.49, 0, 1.33, ry=112):
        box(-.49, 0, .02, .98, .36, .62, s, .06)
    cyl(.50, -.14, 1.33, .035, .28, s, axis="y")
    box(-.02, 0, 1.30, .56, .24, .36, steel("#8f969e", .3), .02)
    for x in (-.18, -.02, .14):
        for z in (1.42, 1.54):
            disc(x, z, .032, .26, dark())
    ring(.30, 0, 1.50, .085, .045, steel("#777d84", .4), rx=90)
    flame(-.02, 0, 1.62, 1.15)
    return {"turn": -24, "size": 2.25}


def m04():
    f = plastic("#15151a", .12)
    lens = [(-.44, .22), (-.18, .28), (.20, .27), (.42, .20), (.44, .02), (.34, -.20), (.10, -.32), (-.14, -.31), (-.36, -.16), (-.46, .04)]
    tint = mat("#ff7a1e", .03, .85, coat=1, second="#7a1e9a", stretch=(.01, .01, 1.6))
    with at(0, 0, .62, rx=8):
        for k in (-1, 1):
            pts = [(k * x + .56 * k, z) for x, z in lens][::k]
            slab([((x - .56 * k) * 1.14 + .56 * k, z * 1.18) for x, z in pts], .10, f, .035, smooth=True)
            slab(pts, .05, tint, .015, smooth=True, y=-.045)
            tube([(1.06 * k, 0, .24), (1.10 * k, .12, .24), (1.08 * k, .8, .20), (1.04 * k, 1.15, .10), (1.02 * k, 1.38, -.14)], [.05, .045, .035, .045, .035], f)
            box(1.00 * k, -.055, .20, .06, .02, .04, gold(), .004)
        tube([(-.14, 0, .16), (0, -.03, .20), (.14, 0, .16)], .055, f)
        tube([(1.02, -.02, .20), (1.12, -.12, -.1), (1.05, -.14, -.34)], .006, mat("#eeeeee", .6))
        with at(1.04, -.15, -.52, rz=-10, ry=8):
            slab(rrect(.34, .40, .04), .012, mat("#ffe23a", .5), .003)
            words("$9", .24, mat("#c01f2a", .4), 0, -.01, 0, .004, "BigShouldersDisplay-ExtraBold")
    return {"turn": -20, "size": 2.2, "float": .22}


def m05():
    s, p = chrome(), paper("#f7f3ea")
    rng = random.Random(5)
    for x in (-.40, .40):
        box(x, .12, .0, .04, .74, 1.22, s, .015)
    box(0, .12, 0, .84, .74, .05, s, .015)
    box(0, .12, 1.20, .84, .74, .05, s, .02)
    slab(rrect(.72, 1.06, .04, 0, .64), .03, s, .01, y=-.24, holes=[circle(.24, 0, .64, 40, 1, 1.35)])
    for i in range(16):
        box(0, -.18 + i * .044, .08, .70, .014, 1.06, p, .004)
    sheet(lambda u, v: ((u - .5) * .52 + .06 * v, -.26 - .42 * v + .1 * math.sin(v * 5), .72 + .28 * v - .62 * v * v + .02 * math.sin(u * 14) * v), p, 24, 24, .008)
    for i in range(30):
        with at(.86 + rng.uniform(-.02, .02), -.42 + rng.uniform(-.02, .02), .015 + i * .024, rz=18 + rng.uniform(-5, 5)):
            sheet(lambda u, v: ((u - .5) * .74, (v - .5) * .74, .012 * math.sin(u * 5 + i) + .010 * math.sin(v * 7 + i * 2)), p, 10, 10, .012)
    for x, y, r in ((-.70, -.72, 10), (-.36, -.92, 50)):
        with at(x, y, .04, rz=r):
            sheet(lambda u, v: ((u - .5) * .7, (v - .5) * .7, .05 * math.sin(u * 6) * math.sin(v * 5 + 1) + .05 * v), p, 20, 20, .008)
    return {"turn": -18, "size": 2.1}


def m06():
    r, w = mat("#c8141c", .22, .35, coat=.8, bump=.5, grain=7), mat("#f7f4ec", .35, coat=.5)
    puff(rrect(1.28, 1.92, .04, 0, 1.05), .34, r, smooth=False, power=.6, lumps=.35)
    for z, k in ((.06, -1), (2.04, 1)):
        for i in range(2):
            slab([(-.64 + j * 1.28 / 32, z + (.05 if j % 2 else -.05) * (k if i == 0 else 0) + (i * -.09 * k)) for j in range(33)] + [(.64, z - .12 * k), (-.64, z - .12 * k)], .028, r, .003)
    slab([(-.44, .72), (-.36, .58), (0, .52), (.36, .58), (.44, .72), (.44, 1.24), (.36, 1.40), (0, 1.46), (-.36, 1.40), (-.44, 1.24)], .03, w, .008, smooth=True, y=-.19)
    words("KETCHUP", .27, r, 0, -.21, .99, .012, "BigShouldersDisplay-ExtraBold", wide=.74)
    words("TEAR HERE", .10, w, 0, -.17, 1.66, .006)
    words("NO, HERE", .10, w, 0, -.17, .32, .006)
    k = mat("#c4120c", .06, coat=1, soft=.2)
    tube([(.56, -.06, 2.02), (.72, -.10, 2.10), (.80, -.12, 1.86), (.79, -.12, 1.4), (.80, -.12, 1.1)], [.05, .10, .085, .05, .075], k)
    ball(.80, -.12, 1.06, .085, k, (1, 1, 1.4))
    ball(.55, -.5, .0, .34, k, (1.3, .8, .20))
    ball(.98, -.36, .0, .10, k, (1.2, .9, .3))
    return {"turn": -18, "lean": 5, "size": 2.25}


def m07():
    s, d, b = chrome(), mat("#8a2e14", .20, coat=1, bump=.12, grain=12, second="#5a1a0a", stretch=(4, 1, 1), soft=.1), mat("#2a0e06", .5)
    box(0, .04, 0, 2.3, 1.46, .16, steel("#9da4ab", .3), .04)
    for k in (-1, 1):
        box(1.12 * k, .04, .10, .10, 1.42, .52, steel("#b6bcc2", .22), .03)
    for i in range(5):
        cyl(-1.08, -.52 + i * .28, .38, .118, 2.16, s, axis="x")
    for i, (y, z, bend) in enumerate(((-.38, .64, .04), (.18, .64, -.03))):
        path = [(-.86, y + bend, z), (-.4, y - bend * .3, z), (0, y, z + .005), (.4, y - bend * .3, z), (.86, y + bend, z)]
        tube(path, .165, d)
        for k in (-1, 1):
            ball(.86 * k, y + bend, z, .165, d)
        for j in range(7):
            x = -.66 + j * .22
            tube([(x - .07, y - .15, z + .04), (x, y - .09, z + .148), (x + .07, y + .02, z + .165)], .016, b)
    glow = neon("#ff7a2a", 9)
    cyl(-1.02, .58, 1.32, .035, 2.04, glow, axis="x")
    box(0, .62, 1.36, 2.24, .30, .10, steel("#b6bcc2", .22), .03)
    for k in (-1, 1):
        cyl(1.06 * k, .66, .5, .035, .9, s)
    return {"turn": -18, "size": 2.2}


def m08():
    s, y, k = steel("#d0d5da", .16), mat("#ffa61a", .10, coat=1, soft=.3), plastic("#17171b", .22)
    box(0, 0, 0, 1.12, .96, 1.22, s, .06)
    slab(rrect(.94, .70, .05, 0, .60), .02, mat("#c81e1e", .3, coat=.6), .006, y=-.485)
    words("NACHO", .34, mat("#ffd02a", .3), 0, -.50, .72, .010, "BigShouldersDisplay-ExtraBold", wide=.80)
    words("CHEESE", .28, mat("#fff4d8", .3), 0, -.50, .45, .010, "BigShouldersDisplay-ExtraBold", wide=.80)
    cyl(0, 0, 1.20, .42, .10, s)
    cyl(0, 0, 1.28, .13, .34, s)
    cyl(0, 0, 1.58, .05, .34, chrome())
    lathe([(0, 1.86), (.24, 1.86), (.28, 1.92), (.24, 2.02), (0, 2.05)], k, smooth=False)
    tube([(0, -.08, 1.50), (0, -.40, 1.60), (0, -.72, 1.54), (0, -.80, 1.34)], [.085, .08, .075, .07], s)
    tube([(0, -.80, 1.36), (.0, -.81, 1.0), (.01, -.80, .60), (0, -.80, .30)], [.062, .040, .030, .045], y)
    with at(0, -.84, 0):
        loft(rrect(.70, .44, .05), [(.0, .82, .78), (.30, 1.05, 1.08)], mat("#f4f0e2", .5), .012)
        ball(0, 0, .28, .30, y, (1.05, .66, .22))
        rng = random.Random(8)
        for i in range(7):
            with at(rng.uniform(-.26, .26), rng.uniform(-.06, .16), .34, rx=rng.uniform(-30, 30), ry=rng.uniform(-35, 35), rz=rng.uniform(0, 90)):
                slab([(-.17, -.12), (.17, -.12), (0, .20)], .022, mat("#f2c24a", .7, bump=.5), .006)
    return {"turn": -22, "size": 2.25}


def m09():
    cup, ice = glass("#f4fbff"), mat("#1a6cf0", .18, glass=.45, bump=1, grain=22, soft=.3, coat=1, second="#0a3ec8", stretch=(2, 2, 1))
    lathe([(0, .02), (.50, .02), (.52, .05), (.70, 1.46), (.73, 1.48)], cup, thick=.02)
    lathe([(0, .05), (.49, .05), (.675, 1.44), (.62, 1.62), (.42, 1.80), (.18, 1.93), (0, 1.96)], ice, smooth=False)
    lathe([(.75, 1.46), (.75, 1.52), (.68, 1.56), (.60, 1.78), (.42, 1.95), (.16, 2.03)], cup, thick=.018)
    ring(0, 0, 1.49, .745, .028, mat("#e8f4ff", .1, glass=.5))
    tube([(-.05, 0, .5), (.12, -.05, 1.9), (.22, -.08, 2.72)], .058, plastic("#e8202a", .2), smooth=False)
    for i in range(7):
        t = .55 + i * .062
        a, b = Vector((-.05 + .27 * t, -.08 * t, .5 + 2.22 * t)), Vector((-.05 + .27 * (t + .026), -.08 * (t + .026), .5 + 2.22 * (t + .026)))
        tube([a, b], .060, plastic("#f8f8f4", .2), smooth=False)
    def band(u, v):
        a, z = u * TAU, .34 + .64 * v + .05 * math.sin(u * TAU * 3)
        r = .535 + (z - .05) * .1277 + .012
        return r * math.cos(a), r * math.sin(a), z
    sheet(band, mat("#f7fbff", .3, coat=.6), 96, 6, .006)
    words("BLUE", .50, mat("#1450d8", .25, coat=.6), 0, -.65, .66, .014, "BigShouldersDisplay-ExtraBold")
    rng = random.Random(9)
    for _ in range(46):
        z = rng.uniform(.1, 1.4)
        a = rng.uniform(-2.9, -.2)
        r = .535 + (z - .05) * .1277 + .012
        ball(r * math.cos(a), r * math.sin(a), z, rng.uniform(.010, .026), mat("#dff2ff", .02, glass=1, ior=1.33), (1, 1, 1.3))
    return {"turn": 0, "size": 2.35}


def m10():
    rng = random.Random(10)
    ice = mat("#e6f6ff", .06, glass=.92, ior=1.31, bump=.3, grain=5)
    for i in range(120):
        z = rng.uniform(.10, 1.42)
        wide = .74 - .20 * max(0, z - .9)
        a, r = rng.random() * TAU, rng.random() ** .5
        with at(wide * r * math.cos(a), .40 * r * math.sin(a), z, rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)):
            box(0, 0, -.10, .21, .21, .21, ice, .035)
    bag = mat("#f2faff", .08, glass=.96, bump=.7, grain=4, ior=1.12)
    puff([(-.92, .04), (0, 0), (.92, .04), (.96, .7), (.88, 1.3), (.42, 1.72), (.16, 1.90), (-.16, 1.90), (-.42, 1.72), (-.88, 1.3), (-.96, .7)], 1.05, bag, lumps=.35, power=.5)
    ring(0, 0, 1.92, .13, .045, mat("#e23a2a", .4))
    for i in range(9):
        a = i * TAU / 9
        tube([(.08 * math.cos(a), .06 * math.sin(a), 1.90), (.16 * math.cos(a), .10 * math.sin(a), 2.05), (.34 * math.cos(a), .16 * math.sin(a), 2.22)], [.05, .05, .02], bag)
    blue = mat("#1546c0", .3, coat=.6)
    words("ICE", .92, blue, 0, -.60, .86, .02, "BigShouldersDisplay-ExtraBold")
    for i in range(7):
        ball(-.52 + i * .17, -.60, 1.28 + .02 * (i % 2), .035, blue, (1, .3, 1.5))
    for x, y in ((-.92, -.55), (.88, -.62), (1.02, -.2)):
        with at(x, y, .10, rz=rng.uniform(0, 90)):
            box(0, 0, -.10, .22, .22, .22, ice, .035)
    return {"turn": -12, "size": 2.15}


def can(r, h, material, print_=None, dent=None):
    s = steel("#d8dde2", .16)
    def wall(u, v):
        a, z = u * TAU, h * v
        k = r
        if v < .07:
            k = r * (.84 + .16 * math.sin(v / .07 * math.pi / 2))
        if v > .90:
            k = r * (1 - .16 * ((v - .90) / .10) ** 1.4)
        x, y = k * math.cos(a), k * math.sin(a)
        if dent:
            for da, dz, size, deep in dent:
                d = math.hypot(((a - da + math.pi) % TAU - math.pi) * r / size, (z - dz) / (size * .62))
                push = deep * math.exp(-d ** 2.4)
                x, y = x * (1 - push), y * (1 - push)
        return x, y, z
    sheet(wall, material, 128, 90, .01, v=(.05, .95))
    sheet(wall, s, 128, 6, .01, v=(0, .05))
    sheet(wall, s, 128, 6, .01, v=(.95, 1))
    lathe([(r * .80, h - .05), (r * .86, h + .01), (r * .82, h + .02), (r * .77, h - .05), (0, h - .05)], s)
    slab_ = [(x, y) for x, y in circle(.13, 0, 0, 24, .75, 1)]
    with at(0, -.10, h - .035, rx=-84):
        slab(slab_, .02, s, .006, holes=[circle(.055, 0, -.04, 14)])
    return wall


def m11():
    red, w = mat("#d01a22", .18, .55, coat=1), mat("#fbf7ee", .25, .1, coat=1)
    wall = can(.56, 1.86, red, dent=[(-1.15, .95, .42, .46), (-2.4, 1.38, .22, .22), (-.35, 1.45, .20, .18)])
    def swoosh(u, v):
        a = -3.3 + u * 3.6
        mid = .52 + .13 * math.sin((a + .4) * 2.0)
        return wall(a / TAU, mid + (v - .5) * .13)
    sheet(swoosh, w, 160, 10, .004, lift=.012)
    sheet(lambda u, v: wall((-3.3 + u * 3.6) / TAU, .43 + .13 * math.sin((-3.3 + u * 3.6 + .4) * 2.0) + (v - .5) * .025), gold(), 160, 3, .004, lift=.012)
    words("COLA", .34, w, -.10, -.60, 1.36, .008, "BigShouldersDisplay-ExtraBold", rz=-8)
    return {"turn": 6, "lean": 5, "size": 2.25}


def m12():
    b, c = mat("#5a2e18", .38, coat=.5), mat("#f3e4c8", .42, coat=.4)
    box(0, 0, 0, .98, .98, 1.40, b, .025)
    box(0, 0, .0, .99, .99, .42, c, .025)
    with at(0, 0, 0):
        with at(rz=90):
            slab([(-.485, 1.39), (.485, 1.39), (.03, 1.86), (-.03, 1.86)], .97, b, .012)
    box(0, 0, 1.84, .97, .06, .28, c, .012)
    for i in range(18):
        box(-.44 + i * .052, -.03, 1.88, .012, .012, .20, mat("#d8c4a0", .5), 0)
    words("CHOCOLATE", .24, c, 0, -.495, 1.12, .010, "BigShouldersDisplay-ExtraBold", wide=.84)
    words("MILK", .46, c, 0, -.495, .80, .010, "BigShouldersDisplay-ExtraBold", wide=.84)
    words("ONE PINT", .11, b, 0, -.50, .20, .006)
    def splash(u, v):
        x = (u - .5) * .985
        return x, -.498, .30 + (.18 + .10 * math.sin(x * 11) + .06 * math.sin(x * 23 + 1)) * v
    sheet(splash, b, 80, 4, .006)
    with at(rz=90):
        words("SHAKE WELL", .15, c, 0, -.495, .92, .008, wide=.8)
    tube([(.20, -.2, 1.72), (.26, -.32, 2.1), (.30, -.36, 2.34), (.50, -.44, 2.50)], .038, mat("#e23a2a", .3))
    ball(.55, -.80, .0, .24, mat("#6a3a20", .06, coat=1), (1.4, .8, .10))
    return {"turn": -28, "size": 2.3}


def m13():
    k, n = mat("#0b0c10", .22, .7, coat=1), mat("#8cff00", .3, glow=1.5)
    wall = can(.54, 2.5, k)
    bolt = [(.10, .98), (-.30, .42), (-.04, .42), (-.20, -.10), (.32, .56), (.04, .56), (.30, .98)]
    with at(0, 0, 1.12):
        for dx, s_ in ((0, 1), ):
            slab([(x * 1.15, z * 1.05 - .15) for x, z in bolt], .05, n, .012, y=-.55)
    for i, (z, a0, a1) in enumerate(((.24, -2.8, -.3), (.32, -2.6, -.6), (2.20, -2.7, -.5))):
        sheet(lambda u, v: wall((a0 + (a1 - a0) * u) / TAU, (z + .03 * v) / 2.5), n, 60, 2, .004, lift=.012)
    words("TUESDAY", .24, mat("#f4f8ee", .3), 0, -.565, .56, .012, "BigShouldersDisplay-ExtraBold", wide=.82)
    words("64 OZ", .10, n, 0, -.56, .40, .006)
    rng = random.Random(13)
    for _ in range(70):
        a, z = rng.uniform(-2.9, -.2), rng.uniform(.2, 2.2)
        ball(.545 * math.cos(a), .545 * math.sin(a), z, rng.uniform(.006, .020), mat("#e8f8ff", .02, glass=1, ior=1.33), (1, 1, 1.35))
    return {"turn": -8, "size": 2.35}


def m14():
    g, o = glass("#fff4e6"), liquid("#ff6a0a")
    shape = [(0, .02), (.36, .02), (.42, .06), (.42, 1.10), (.40, 1.28), (.28, 1.56), (.19, 1.80), (.175, 2.10), (.195, 2.12), (.195, 2.20)]
    lathe(shape, g, thick=.03)
    lathe([(0, .05), (.39, .05), (.395, 1.10), (.375, 1.27), (.255, 1.55), (.168, 1.78), (.16, 1.88), (0, 1.88)], mat("#ff6a10", .05, glass=.35, soft=.4, glow=.25, ior=1.33))
    for i in range(14):
        a = i * TAU / 14
        tube([(.425 * math.cos(a), .425 * math.sin(a), .12), (.425 * math.cos(a), .425 * math.sin(a), .36)], .018, g)
    sheet(lambda u, v: (.436 * math.sin((u - .5) * 3), -.436 * math.cos((u - .5) * 3), .52 + .46 * v), mat("#fff6e2", .5), 40, 2, .005)
    words("ORANGE", .24, mat("#e2540a", .3), 0, -.445, .80, .008, "BigShouldersDisplay-ExtraBold", wide=.52)
    words("THAT SUMMER", .075, mat("#7a3a12", .4), 0, -.445, .62, .004)
    a, b = Vector((-.10, .05, .4)), Vector((.16, -.06, 2.72))
    for i in range(16):
        tube([a.lerp(b, i / 16), a.lerp(b, (i + 1) / 16)], .042, paper("#f8f4ea") if i % 2 else mat("#e2341e", .6), smooth=False)
    rng = random.Random(14)
    for _ in range(60):
        t, z = rng.uniform(-2.9, -.2), rng.uniform(.1, 1.3)
        ball(.432 * math.cos(t), .432 * math.sin(t), z, rng.uniform(.006, .018), mat("#fff6ec", .02, glass=1, ior=1.33), (1, 1, 1.35))
    with at(.62, -.30, .035, rz=20):
        lathe([(0, 0), (.13, 0), (.15, -.03), (.16, -.03)], mat("#e2341e", .3, .4), thick=.02)
    return {"turn": 0, "size": 2.4}


def m15():
    p, ink_ = paper("#f8f6f0"), mat("#26262c", .8)
    def strip(u, v):
        if v < .62:
            t = v / .62
            return (u - .5) * .74, .12 * math.sin(t * 6.5) - .08, 2.4 - 2.1 * t
        t = (v - .62) / .38
        a = -math.pi / 2 + .0 + t * TAU * 1.55
        r = .34 - .13 * t
        return (u - .5) * .74 + .05 * t, -.10 - .34 * 0 - t * .18 - r * math.cos(a) * 1.15, .30 + 0 * t + (r * math.sin(a) + .34) * .95 - .26 * t * 0
    sheet(strip, p, 8, 260, .008)
    rng = random.Random(15)
    for i in range(27):
        v = .11 + i * .0185
        sheet(strip, ink_, 1, 1, .002, u=(.10, .10 + rng.uniform(.22, .46)), v=(v, v + .005), lift=-.010)
        sheet(strip, ink_, 1, 1, .002, u=(.76, .90), v=(v, v + .005), lift=-.010)
    for k in range(26):
        w = .008 + .010 * (k * 7 % 3)
        sheet(strip, ink_, 1, 3, .002, u=(.16 + k * .026, .16 + k * .026 + w), v=(.036, .072), lift=-.010)
    for k in range(5):
        box(-.52 + k * .05, -.78, .035, .20, .56, .03, mat(("#e23a6a", "#f4f0ea")[k % 2], .3), .006) if k == 0 else None
    box(.70, -.62, .0, .56, .20, .13, mat("#e2447a", .3, coat=.5), .02)
    words("GUM", .10, mat("#fff4f4", .3), .70, -.725, .065, .004)
    return {"turn": -24, "size": 2.3}


def m16():
    w, r, k = wood("#c08a4e", "#8a5a2c"), plastic("#e02a22", .25), rubber()
    tube([(0, 0, 0), (0, 0, .8), (0, 0, 1.62)], [.075, .07, .065], w)
    cyl(0, 0, 0, .085, .32, rubber("#1d1d22"), bevel=.03)
    lathe([(.066, 1.40), (.09, 1.42), (.09, 1.62), (.12, 1.70)], r)
    box(0, 0, 1.66, 1.62, .22, .16, r, .04)
    box(0, .02, 1.80, 1.56, .035, .22, k, .008)
    box(0, .10, 1.78, 1.56, .10, .05, r, .02)
    sponge = mat("#f2c838", .95, bump=1, grain=30, second="#d8a820", stretch=(6, 6, 6))
    box(0, -.18, 1.68, 1.52, .18, .30, sponge, .04)
    net = mat("#f7f3e8", .8)
    wet = mat("#cfeeff", .02, glass=1, ior=1.33)
    rng = random.Random(16)
    for _ in range(26):
        ball(rng.uniform(-.72, .72), -.28, rng.uniform(1.68, 1.94), rng.uniform(.012, .034), wet, (1, .7, 1.2))
    for x, z in ((-.42, 1.50), (.30, 1.36), (.52, 1.54)):
        ball(x, -.20, z, .038, wet, (1, 1, 1.7))
    return {"turn": -22, "lean": -10, "size": 2.3, "float": .02}


def m17():
    r, s, k = paint("#d8261c", .24), chrome(), rubber()
    box(0, 0, 0, .94, .74, .16, steel("#8b9198", .4), .03)
    box(0, 0, .14, .84, .64, 1.60, r, .06)
    slab(rrect(.92, .52, .10, 0, 2.02), .34, mat("#f6f2e6", .3, coat=.6), .04)
    words("AIR", .50, r, 0, -.18, 2.02, .02, "BigShouldersDisplay-ExtraBold")
    slab(rrect(.62, .40, .04, 0, 1.46), .03, s, .01, y=-.33)
    words("$2.00", .22, mat("#ffb84a", .4, glow=2.2), 0, -.355, 1.50, .008, "BigShouldersDisplay-ExtraBold")
    box(.18, -.35, 1.31, .03, .02, .09, dark(), .004)
    words("FREE", .13, mat("#f6f2e6", .4), -.0, -.335, 1.14, .008)
    box(0, -.34, 1.135, .34, .012, .016, mat("#111111", .5), 0)
    coil = []
    for i in range(4 * 24):
        a = TAU * i / 24
        coil.append((.02 + .29 * math.cos(a), -.42 - i * .0016, .66 + .29 * math.sin(a)))
    coil += [(.42, -.60, .42), (.66, -.66, .12), (.98, -.55, .05), (1.12, -.2, .05)]
    tube(coil, .034, k)
    cyl(.02, -.32, .66, .06, .30, s, axis="-y")
    with at(1.12, -.2, .05, rz=70):
        cyl(0, 0, 0, .045, .24, brass(), axis="x")
    return {"turn": -24, "size": 2.35}


def m18():
    r, w, s, k = paint("#c4201c", .2), paint("#f4efe2", .28), chrome(), rubber()
    box(0, 0, 0, .98, .62, .12, steel("#7f868d", .4), .02)
    box(0, 0, .10, .88, .54, .98, r, .05)
    box(0, 0, 1.06, .92, .58, .06, s, .02)
    box(0, 0, 1.10, .88, .54, .62, w, .05)
    slab(rrect(.70, .42, .03, 0, 1.42), .03, dark(), .008, y=-.275)
    for i, (label, value) in enumerate((("SALE", "20.00"), ("GAL", "4.4 4"))):
        z = 1.52 - i * .18
        words(value, .15, mat("#ffb84a", .4, glow=2.2), .10, -.30, z, .005)
        words(label, .06, mat("#c8c8c8", .5), -.27, -.30, z, .003)
    lathe([(0, 1.72), (.16, 1.72), (.18, 1.76), (.18, 1.80)], s)
    with at(0, 0, 2.06):
        slab(circle(.32), .20, mat("#fff6e0", .3, glow=.9, coat=1), .06)
        ring(0, -.09, 0, .31, .028, r, rx=90)
        words("4", .46, r, 0, -.115, 0, .014, "BigShouldersDisplay-ExtraBold")
    slab(rrect(.62, .30, .04, 0, .72), .02, w, .006, y=-.275)
    words("REGULAR", .15, r, 0, -.292, .72, .008, "BigShouldersDisplay-ExtraBold", wide=.52)
    tube([(.46, .0, 1.30), (.72, -.05, 1.22), (.80, -.06, .70), (.66, -.10, .28), (.54, -.14, .50), (.53, -.12, .86)], .036, k)
    box(.50, -.06, .92, .16, .16, .14, s, .02)
    with at(.60, -.10, .98, ry=-24):
        slab([(-.05, -.12), (.07, -.12), (.09, .22), (.22, .30), (.46, .42), (.44, .48), (.16, .40), (-.02, .34)], .09, r, .02)
        tube([(.20, 0, .35), (.40, 0, .45), (.54, 0, .40)], .030, s)
        tube([(.12, 0, .22), (.22, 0, .06), (.08, 0, -.06)], .014, s)
    return {"turn": -22, "size": 2.35}


def m19():
    s, b, k = steel("#b9c0c7", .2), paint("#1c4fb0", .22), plastic("#101014", .16)
    box(0, .10, 0, 1.18, .30, 2.02, s, .04)
    slab(rrect(1.22, .36, .06, 0, 2.18), .24, mat("#1a4fd0", .3, glow=.25, coat=1), .03, y=.08)
    words("PHONE", .28, mat("#ffffff", .3, glow=1.6), 0, -.05, 2.18, .012, "BigShouldersDisplay-ExtraBold")
    box(.14, -.10, .56, .74, .20, 1.22, k, .04)
    box(.14, -.20, .60, .66, .03, .22, s, .01)
    slab(rrect(.42, .52, .03, .22, 1.20), .02, s, .006, y=-.205)
    for r in range(4):
        for c in range(3):
            slab(rrect(.09, .085, .015, .10 + c * .12, 1.37 - r * .115), .04, mat("#e9ecef", .3, .4), .010, y=-.22)
            words("123456789*0#"[r * 3 + c], .055, dark(), .10 + c * .12, -.244, 1.37 - r * .115, .002)
    box(.22, -.21, 1.56, .22, .02, .10, s, .006)
    box(.22, -.222, 1.59, .09, .01, .014, dark(), 0)
    box(.14, -.225, .66, .16, .02, .10, dark(), .008)
    with at(-.36, -.20, 1.20):
        tube([(0, -.02, .42), (0, -.07, .28), (0, -.07, -.28), (0, -.02, -.42)], [.075, .062, .062, .075], k)
        for z in (-.40, .40):
            cyl(0, .05, z, .125, .13, k, axis="-y", bevel=.04)
        box(0, .10, .22, .22, .14, .10, s, .02)
    cord = [(-.36, -.20, .78), (-.40, -.32, .42), (-.20, -.38, .24), (.05, -.34, .30), (.16, -.24, .52)]
    tube(cord, .032, s)
    words("25\u00a2", .10, s, -.36, -.055, 1.80, .004)
    return {"turn": -20, "size": 2.35}


def m20():
    p = mat("#efe6cc", .6, wear=.1)
    folds = 7
    def leaf(u, v):
        x = (u - .5) * 2.1
        zig = abs(((u * folds) % 2) - 1)
        rogue = .22 * max(0, v - .5) * math.sin(u * 9)
        return x * (.94 + .06 * v), -.24 * zig + .30 * (v - .5) * math.sin(u * 5) + rogue, .05 + 1.75 * v + .10 * math.sin(u * 7 + 1) * v - .22 * max(0, u - .78) * 4 * v
    sheet(leaf, p, folds * 14, 40, .010)
    def road(path, wide, color, lift=.012):
        for (u0, v0), (u1, v1) in zip(path, path[1:]):
            n = 10
            sheet(lambda a, b: leaf(u0 + (u1 - u0) * a + (b - .5) * wide * .5, v0 + (v1 - v0) * a + (b - .5) * wide), color, n, 1, .003, lift=lift)
    sheet(leaf, mat("#8fc6dc", .6), 60, 12, .003, u=(.0, .30), v=(.0, .34), lift=.009)
    sheet(leaf, mat("#b6d89a", .6), 60, 12, .003, u=(.56, .88), v=(.55, .92), lift=.009)
    red, blue, dim = mat("#d8301e", .5), mat("#2458b8", .5), mat("#b49a6a", .6)
    for path in ([(.02, .72), (.3, .66), (.6, .30), (.98, .24)], [(.18, .98), (.24, .6), (.34, .3), (.36, .02)], [(.66, .02), (.7, .4), (.86, .7), (.9, .98)], [(.02, .5), (.5, .52), (.98, .6)]):
        road(path, .012, dim)
    road([(.06, .10), (.22, .30), (.40, .44), (.55, .62), (.78, .72), (.96, .88)], .030, red, .016)
    road([(.05, .90), (.35, .80), (.52, .5), (.58, .2), (.8, .08)], .022, blue, .014)
    x, y, z = leaf(.55, .62)
    with at(x, y - .08, z):
        slab([(0, -.02), (.14, .24), (.12, .38), (0, .44), (-.12, .38), (-.14, .24)], .08, mat("#e0241c", .2, coat=1), .03, smooth=True)
        ball(0, -.05, .28, .055, mat("#fff4ea", .3))
    return {"turn": -12, "size": 2.2}


def m21():
    red, y, meat = mat("#b8141a", .2, .3, coat=.9, bump=.4, grain=9), mat("#ffcf1e", .25, coat=.8), mat("#6e2416", .45, coat=.5, bump=.8, grain=20, second="#4a1409", stretch=(3, 3, 3))
    tube([(0, 0, 0), (0, 0, 1.25), (.01, 0, 2.5)], .215, meat)
    ball(.01, 0, 2.5, .212, meat, (1, 1, .55))
    lathe([(.05, -.16), (.16, -.06), (.235, .02), (.24, 1.55), (.25, 1.62)], red, thick=.014)
    for i in range(9):
        a = i * TAU / 9 + .2
        def peel(u, v, a=a):
            t = a + (u - .5) * .50 * (1 - v * .85)
            r = .245 + .30 * v ** 1.6
            return r * math.cos(t), r * math.sin(t), 1.60 + .30 * v - .42 * v * v
        sheet(peel, red if i % 2 else y, 6, 14, .010)
    slab([(-.26, -.18), (.26, -.18), (.24, -.30), (.12, -.26), (0, -.32), (-.12, -.26), (-.24, -.30)], .04, red, .008)
    for z in (.10, 1.44):
        lathe([(.246, z), (.246, z + .07)], y, thick=.006)
    with at(0, -.255, .78, ry=-90):
        words("BEEF STICK", .27, y, 0, 0, 0, .012, "BigShouldersDisplay-ExtraBold", wide=1.12)
    return {"turn": -14, "lean": 24, "size": 2.4, "float": .06}


def m22():
    b, d, r = mat("#b97b42", .55, coat=.3, wear=.3, second="#9a6030", stretch=(1, 1, 1)), mat("#5a3218", .5, coat=.3), paint("#d02a20", .2)
    box(0, 0, 0, 1.0, .82, .12, mat("#17171b", .2, coat=1), .05)
    ball(0, .10, .48, .38, b, (.92, .95, 1.05))
    for k in (-1, 1):
        ball(.27 * k, .18, .30, .24, b, (.75, 1.1, 1))
        tube([(.15 * k, -.16, .62), (.16 * k, -.24, .35), (.16 * k, -.26, .17)], [.12, .095, .09], b)
        ball(.16 * k, -.31, .16, .105, b, (1, 1.35, .75))
    ball(0, -.18, .56, .20, mat("#f0dcb8", .6), (.8, .6, 1.3))
    tube([(.10, .45, .30), (.30, .62, .42), (.36, .62, .68)], [.07, .055, .025], b)
    helix(0, 0, .86, .085, .22, 4, .016, chrome())
    ring(0, 0, .84, .18, .055, r)
    disc(0, .72, .07, .025, gold(), y=-.23)
    with at(0, -.02, 1.46, rx=6, ry=9):
        ball(0, 0, .02, .56, b, (1.06, .94, .92))
        ball(0, -.44, -.16, .31, mat("#f0dcb8", .6), (1.0, .85, .72))
        ball(0, -.70, -.05, .105, mat("#111114", .12, coat=1), (1.25, .8, .85))
        tube([(-.13, -.69, -.26), (-.05, -.715, -.30), (0, -.715, -.22), (.05, -.715, -.30), (.13, -.69, -.26)], .014, dark())
        for k in (-1, 1):
            ball(.21 * k, -.455, .11, .092, mat("#0c0c10", .05, coat=1), (1, .6, 1.12))
            ball(.24 * k - .03, -.512, .15, .024, neon("#ffffff", 3))
            tube([(.12 * k, -.50, .27), (.21 * k, -.49, .31), (.29 * k, -.44, .28)], .020, d)
            with at(.54 * k, .02, .12, ry=12 * k):
                ball(0, 0, -.16, .30, d, (.36, .78, 1.12))
    return {"turn": -18, "size": 2.25}


def m23():
    s, r, w = steel("#7d848c", .35), paint("#c81e28", .22), mat("#fff4d8", .3, glow=1.0)
    for x in (-.14, .14):
        cyl(x, .05, 0, .055, 1.4, s)
    slab([(-1.02, 1.16), (.62, 1.16), (.62, 1.02), (1.02, 1.42), (.62, 1.82), (.62, 1.68), (-1.02, 1.68)], .22, r, .03)
    words("GAS", .50, neon("#fff0c0", 4), -.62, -.13, 1.42, .018, "BigShouldersDisplay-ExtraBold")
    words("ICE \u2022 BAIT", .24, neon("#ffd24a", 3), .16, -.13, 1.42, .014, wide=.80)
    star_ = star(16, .56, .42, -.45, 2.25)
    slab(star_, .20, mat("#1470d8", .22, coat=1), .025)
    ring(-.45, -.11, 2.25, .37, .016, neon("#7ae0ff", 7), rx=90)
    words("OPEN", .25, neon("#ff5ab0", 5), -.45, -.12, 2.31, .014, "BigShouldersDisplay-ExtraBold")
    words("ALWAYS", .13, neon("#ffffff", 3), -.45, -.12, 2.12, .010)
    slab(rrect(1.18, .32, .04, 0, .78), .14, mat("#f4efe2", .4), .02)
    words("$ 1.49 9/10", .20, dark(), 0, -.08, .78, .008, wide=1.0)
    rim = [(-1.02, 1.16), (.62, 1.16), (.62, 1.02), (1.02, 1.42), (.62, 1.82), (.62, 1.68), (-1.02, 1.68)]
    for (ax, az), (bx, bz) in zip(rim, rim[1:] + rim[:1]):
        n = max(1, int(math.hypot(bx - ax, bz - az) / .092))
        for i in range(n):
            x, z = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            cx, cz = -.1, 1.42
            ball(x + (cx - x) * .035, -.115, z + (cz - z) * .10, .024, neon("#ffe2a0", 9))
    tube([(-.14, .05, 1.6), (-.45, .08, 2.0)], .05, s, smooth=False)
    box(0, .05, 0, .7, .4, .06, s, .02)
    return {"turn": -16, "size": 2.3}


def m24():
    c, k, b = paper("#f6f1e6"), plastic("#15120f", .3), mat("#8a5a34", .85, bump=.4, grain=40)
    lathe([(0, .03), (.44, .03), (.46, 0), (.48, .02), (.66, 1.66), (.69, 1.68), (.68, 1.72)], c, thick=.02)
    lathe([(.545, .50), (.645, 1.28)], b, thick=.045)
    for i in range(60):
        a = i * TAU / 60
        tube([(.572 * math.cos(a), .572 * math.sin(a), .52), (.668 * math.cos(a), .668 * math.sin(a), 1.26)], .010, b, smooth=False)
    lathe([(.72, 1.64), (.73, 1.74), (.69, 1.78), (.66, 1.92), (.60, 1.95), (.56, 1.88), (0, 1.88)], k)
    ball(.0, -.46, 1.885, .055, dark(), (1.5, .7, .2))
    ring(0, 0, 1.70, .715, .022, k)
    slab(circle(.27, 0, .92, 48), .02, mat("#f6f1e6", .6), .005, y=-.665)
    words("LARGE", .19, mat("#3a1e10", .6), 0, -.68, .97, .006, "BigShouldersDisplay-ExtraBold")
    words("VERY", .09, mat("#c0392b", .6), 0, -.68, .81, .004)
    steam = mat("#ffffff", .9, glass=.0, soft=.9)
    ball(.72, -.52, .0, .22, mat("#2a140a", .04, coat=1), (1.5, .8, .08))
    for x, y, r in ((-.66, -.74, 20), (-.52, -.86, -14)):
        with at(x, y, .02, rz=r):
            slab([(-.30, 0), (.30, 0), (.30, .13), (-.30, .13)], .012, paper("#fbfaf6"), .002) if False else box(0, 0, 0, .42, .11, .03, paper("#fbfaf6"), .01)
    return {"turn": -6, "size": 2.3}


def m25():
    s, g, k = chrome(), gold(), dark()
    with at(0, 0, 1.08, rx=90):
        lathe([(0, .30), (.18, .30), (.26, .24), (.34, .15), (.60, .12), (.84, .16), (.93, .14), (1.02, .05), (1.08, .02), (1.08, -.04)], s, thick=.02)
        for r, h in ((.36, .15), (.86, .162), (.97, .10)):
            ring(0, 0, h, r, .014, g)
        for i in range(10):
            with at(rz=36 * i):
                with at(.60, 0, .125):
                    slab_ = [(x, z) for x, z in circle(.13, 0, 0, 24, 1.45, .62)]
                    with at(rx=-90):
                        slab(slab_, .03, k, .008)
                    ring(0, 0, .01, .13, .016, s, squash=(1.5, .66, 1))
        lathe([(0, .335), (.12, .33), (.14, .30)], g)
        with at(0, 0, .335, rx=-90):
            slab(star(5, .09, .038), .03, s, .006)
    with at(.34, -.42, .98, ry=0):
        for i in range(7):
            ring(-.30 + .0 + i * .05, .04 - .018 * i, .42 - i * .066, .052, .013, g, rx=90 if i % 2 else 25, ry=30)
        ring(.02, -.06, -.10, .12, .022, g, rx=90)
        with at(.02, -.07, -.18, ry=8):
            ring(0, 0, -.12, .115, .036, g, rx=90)
            tube([(0, 0, -.24), (0, 0, -.72)], .032, g)
            slab([(0, -.72), (.16, -.72), (.16, -.64), (.10, -.62), (.16, -.58), (.16, -.50), (0, -.50)], .045, g, .008)
        with at(.24, -.02, -.24, ry=-20):
            slab(rrect(.30, .50, .05, 0, -.18), .05, mat("#c8202a", .25, coat=1), .012)
            words("REST", .10, mat("#ffffff", .4), 0, -.03, -.10, .005, "BigShouldersDisplay-ExtraBold")
            words("ROOM", .10, mat("#ffffff", .4), 0, -.03, -.24, .005, "BigShouldersDisplay-ExtraBold")
    return {"turn": -14, "size": 2.25}
