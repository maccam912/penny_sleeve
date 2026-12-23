from kit import *
import house


def m00():
    w, tip = mat("#f6f7fa", .08, coat=1), mat("#dfe3ea", .5, soft=.3)
    ball(0, 0, 1.9, .52, w, (1, .92, .96), ry=16)
    tube([(.16, 0, 1.82), (.24, 0, 1.4), (.26, 0, .55), (.26, 0, .30)], [.24, .185, .175, .17], w)
    cyl(.26, 0, .16, .165, .16, chrome(), bevel=.03)
    with at(-.42, -.18, 1.98, rx=28, ry=-66):
        lathe([(.17, 0), (.20, .10), (.35, .16), (.38, .26), (.30, .44), (.17, .50), (.14, .46), (.14, .2)], tip, smooth=False)
        lathe([(0, .30), (.14, .30)], dark())
    with at(.10, -.47, 1.92, rx=-8):
        slab(rrect(.10, .30, .05, 0, 0), .03, dark(), .01)
    with at(.26, -.178, 1.02):
        slab(rrect(.055, .30, .027, 0, 0), .02, mat("#c9ced6", .3), .006)
    c = neon("#b48cff", 5)
    for i, r in enumerate((.30, .46, .62)):
        tube([(-.86 - r * math.cos(t), -.30, 2.06 + r * math.sin(t)) for t in [math.radians(a) for a in range(-32, 33, 8)]], .018, c)
    return {"turn": -12, "size": 2.2, "float": .10}


def m01():
    from garage import hand
    k = knit("#c4342c")
    hand(k, -1, .46)
    white = knit("#f1e9d8")
    for i in range(24):
        t = i * TAU / 24
        tube([(.43 * math.cos(t), .23 * math.sin(t), -.44), (.44 * math.cos(t), .24 * math.sin(t), .06)], .056, k if i % 2 else knit("#a82822"))
    for i in range(-3, 4):
        for z in (.36, .50, .64):
            if (i + round(z * 10)) % 2 == 0:
                slab([(i * .105, z - .055), (i * .105 + .045, z), (i * .105, z + .055), (i * .105 - .045, z)], .02, white, .004, y=-.235)
    slab(star(8, .15, .06, 0, .98), .02, white, .004, y=-.240)
    return {"turn": -14, "lean": -10, "size": 2.3, "float": .08}


def key(m, kind):
    if kind % 3 == 0:
        slab(circle(.17, 0, -.16, 30), .045, m, .01, holes=[circle(.045, 0, -.06, 14)])
    elif kind % 3 == 1:
        slab(rrect(.32, .28, .08, 0, -.15), .045, m, .01, holes=[circle(.045, 0, -.06, 14)])
    else:
        ring(0, 0, -.14, .13, .035, m, rx=90)
    teeth = [(-.055, -.28), (.055, -.28), (.055, -.42)]
    for i in range(5):
        teeth += [(.055 - .035 * ((i * kind + 1) % 3) / 2, -.46 - i * .075), (.055, -.495 - i * .075)]
    slab(teeth + [(.02, -.92), (-.055, -.88)], .035, m, .006)
    slab([(-.012, -.32), (.008, -.32), (.008, -.84), (-.012, -.82)], .04, dark(), .001)


def m02():
    metals = [brass(), steel("#d3d8de", .18), mat("#8a7a5c", .4, 1, second="#5e4e34", stretch=(2, 2, 2)), copper(), steel("#aab0b8", .3)]
    ring(0, 0, 1.55, .62, .035, steel(), rx=90)
    ring(0, .03, 1.55, .605, .030, steel(), rx=90)
    for i in range(9):
        a = math.radians(-90 + (i - 4) * 19)
        with at(.62 * math.cos(a), -.05 - .045 * (i % 3), 1.55 + .62 * math.sin(a) + .10, ry=-(i - 4) * 13, rz=(i % 3 - 1) * 16, s=1.12):
            key(metals[i % 5], i + 1)
    with at(.60, -.02, 1.95, ry=-28):
        slab(rrect(.34, .62, .08, 0, .30), .05, leather("#7a3a1c"), .015)
        words("9", .30, gold(), 0, -.03, .32, .008, "BigShouldersDisplay-ExtraBold")
    return {"turn": -14, "size": 2.25, "float": .10}


def dial(r, face, ink_, hands, y=0, numerals=True, seconds="#c8281e"):
    """A clock face looking at the camera, centered on the origin."""
    disc(0, 0, r, .03, face, y=y)
    for i in range(60):
        with at(0, y - .018, 0, ry=6 * i):
            big = i % 5 == 0
            box(0, 0, r * (.84 if big else .89), r * (.030 if big else .010), .006, r * (.09 if big else .04), ink_, 0)
    if numerals:
        for i, n in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
            a = math.radians(90 - 30 * i)
            words(n, r * .20, ink_, r * .70 * math.cos(a), y - .02, r * .70 * math.sin(a), .003, "YoungSerif-Regular")
    for angle, n, w in ((hands[0], .46, .040), (hands[1], .70, .028)):
        with at(0, y - .035, 0, ry=angle):
            slab([(-r * w, -r * .10), (r * w, -r * .10), (r * w * 1.6, r * n * .72), (0, r * n), (-r * w * 1.6, r * n * .72)], .012, ink_, .002)
    if seconds:
        with at(0, y - .045, 0, ry=hands[0] + 97):
            box(0, 0, -r * .16, r * .018, .008, r * .95, mat(seconds, .3), 0)
    disc(0, 0, r * .05, .03, brass(), y=y - .05)


def m03():
    b = gold(.2)
    with at(0, 0, .95):
        with at(rx=90):
            lathe([(0, -.16), (.60, -.14), (.84, -.04), (.88, .04), (.86, .10), (.78, .14), (.74, .10)], b)
            ring(0, 0, .11, .80, .028, b)
        dial(.75, mat("#f7f0de", .35, coat=.4), mat("#1c1a20", .4), (-52, 62), y=-.09)
        with at(rx=90):
            lathe([(0, .185), (.35, .175), (.60, .145), (.75, .11)], glass(), smooth=True)
        cyl(0, 0, .86, .075, .12, b)
        cyl(0, 0, .97, .105, .13, b)
        for i in range(16):
            a = i * TAU / 16
            cyl(.105 * math.cos(a), .105 * math.sin(a), .98, .012, .11, b, sides=8)
        ring(0, 0, 1.18, .15, .028, b, rx=90)
        for i in range(17):
            t = i / 16
            x, z = .10 + 1.02 * t, 1.24 + .16 * math.sin(t * 2.8) - 1.55 * t ** 2.2
            ring(x, -.10 * t, z, .062, .016, b, rx=90 if i % 2 else 20, ry=20 + 70 * t)
    return {"turn": -20, "size": 2.25, "float": .06}


def m04():
    f, tip = mat("#6a3414", .15, coat=1, second="#2a1006", stretch=(2.2, 2.2, 2.2)), chrome()
    with at(0, 0, .66, rx=10):
        for k in (-1, 1):
            ring(.52 * k, 0, 0, .44, .055, f, rx=90, squash=(1.06, 1, .96))
            with at(.52 * k, 0, 0, rx=90):
                lathe([(0, .035), (.25, .028), (.43, .0)], glass("#e6f2ff"), smooth=True)
            box(.98 * k, .02, .06, .08, .06, .13, f, .02)
            disc(1.0 * k - .02 * k, .13, .018, .10, tip)
            tube([(1.0 * k, .05, .13), (1.01 * k, .55, .13), (.98 * k, 1.05, .10), (.95 * k, 1.30, -.12), (.94 * k, 1.42, -.32)], [.04, .036, .04, .05, .045], f)
        tube([(-.12, 0, .12), (-.05, -.03, .20), (.05, -.03, .20), (.12, 0, .12)], .05, f)
        for k in (-1, 1):
            ball(.10 * k, .08, -.02, .05, mat("#f4e8e0", .2, glass=.5), (.5, 1, 1.4), ry=14 * k)
    return {"turn": -26, "size": 2.2, "float": .20}


def m05():
    y, w = paint("#f2b01c", .3), wood("#e0b67e", "#c0905a")
    hexa = [(math.cos(TAU * i / 6), math.sin(TAU * i / 6)) for i in range(6)]
    rng = random.Random(5)
    loft(hexa, [(.62, .19, .19), (2.05, .19, .19)], y, .02)
    lathe([(.012, .10), (.182, .66)], w)
    lathe([(0, .0), (.045, .175), (.05, .20)], mat("#1a1a1f", .35, .4))
    lathe([(.192, 2.03), (.198, 2.05), (.198, 2.12), (.185, 2.14), (.198, 2.17), (.198, 2.24), (.185, 2.26), (.198, 2.29), (.198, 2.36)], mat("#d6dade", .2, 1))
    lathe([(.185, 2.34), (.19, 2.50), (.16, 2.60), (.05, 2.63), (0, 2.63)], mat("#e87a86", .7, bump=.3))
    for _ in range(26):
        a, z = rng.uniform(-3.0, -.1), rng.uniform(1.18, 1.98)
        with at(.170 * math.cos(a), .170 * math.sin(a), z, rz=math.degrees(a), ry=rng.uniform(-30, 30)):
            ball(0, 0, 0, .046, w, (.55, 1.4, .62))
            ball(.018, 0, 0, .030, mat("#8a5a2c", .8), (.6, 1.3, .6))
    words("NO. 2", .12, mat("#1c5a34", .4), 0, -.172, .94, .004, ry=-90)
    return {"turn": -20, "lean": 26, "size": 2.35, "float": .05}


def m06():
    r, s = paint("#d0402a", .2), chrome()
    goo = mat("#9cff2a", .2, glow=2.6, coat=1)
    box(0, 0, 0, 1.75, .74, .72, r, .10)
    box(0, 0, .705, 1.60, .60, .06, goo, .02)
    with at(0, .37, .76, rx=7):
        with at(0, -.37, 0, rz=90):
            slab([(-.37, 0), (.37, 0)] + circle(.37, 0, .30, 24, 1, 1, 0, 180), 1.75, r, .05)
        box(0, -.37, .01, 1.79, .77, .03, s, .01)
        tube([(-.30, -.37, .66), (-.30, -.37, .84), (-.22, -.37, .90), (.22, -.37, .90), (.30, -.37, .84), (.30, -.37, .66)], .04, plastic("#17171b"))
    box(0, 0, .69, 1.79, .77, .03, s, .01)
    for x in (-.50, .50):
        box(x, -.39, .56, .16, .05, .26, s, .015)
    tape = mat("#e8dcb8", .6)
    with at(0, -.375, .36, ry=-4):
        box(0, 0, -.17, 1.30, .012, .34, tape, .003)
        words("DO NOT OPEN", .24, mat("#1c1c20", .6), 0, -.012, 0, .004, "Kalam-Regular", wide=1.14)
    for x, n in ((-.72, .30), (-.30, .14), (.24, .20), (.70, .42)):
        tube([(x, -.36, .72), (x, -.40, .68), (x + .01, -.395, .70 - n)], [.05, .045, .035], goo)
        ball(x + .01, -.395, .69 - n, .044, goo, (1, 1, 1.3))
    for x, z, r_ in ((-.4, 1.62, .05), (.1, 1.75, .035), (.5, 1.58, .045)):
        ball(x, -.2, z, r_, mat("#c4ff6a", .03, glass=.8, glow=.3))
    return {"turn": -22, "size": 2.15}


def m07():
    c, a, w = mat("#18b0a8", .12, glass=.25, coat=1), mat("#ff6fa8", .08, glass=.4, coat=1, soft=.3), chrome()
    plan = circle(1, 0, 0, 40, 1.0, .78)
    loft(plan, [(0, .90, .90), (.06, .98, .98), (.34, 1.0, 1.0)], c, .02)
    loft(plan, [(.30, .93, .92), (.345, .93, .92)], mat("#0d5c58", .4))
    with at(0, .74, .36, rx=-104):
        with at(0, -.76, 0):
            loft(plan, [(0, 1.0, 1.0), (.22, .98, .98), (.30, .90, .90)], c, .02)
    with at(0, -.06, .42, rx=26):
        arch = [(.56 * math.cos(math.radians(t)) , -.50 * math.sin(math.radians(t)) + .16, 0) for t in range(-14, 195, 8)]
        def plate(u, v):
            t = math.radians(-6 + 192 * u)
            k = v
            return .52 * math.cos(t) * k, (-.46 * math.sin(t)) * k + .16 * 1, .16 * (1 - k * k) + .02
        sheet(plate, a, 40, 12, .05)
        tube([(x * 1.06, y * 1.08, .10) for x, y, z in arch], .016, w)
        for k in (-1, 1):
            tube([(.56 * k, .2, .10), (.70 * k, .06, .05), (.66 * k, -.12, .16), (.54 * k, -.08, .10)], .016, w)
    words("RETAINER", .16, mat("#ffffff", .4), 0, -.79, .17, .010, "BigShouldersDisplay-ExtraBold")
    return {"turn": -20, "size": 2.1}


def m08():
    c, b = mat("#f0e4c4", .22, coat=.6, soft=.2), mat("#6a3c1c", .3, coat=.6)
    lathe([(.10, 0), (.15, .0), (.17, .04), (.17, .16), (.13, .22), (.125, .5), (.14, .52), (.14, .60), (.125, .62), (.13, 1.70), (.165, 1.73), (.165, 1.86), (.14, 1.89)], c)
    lathe([(.14, 1.86), (.15, 1.92), (.15, 2.18), (.13, 2.40), (.075, 2.60), (.05, 2.62), (0, 2.62)], b)
    for i, z in enumerate((.36, .70, .86, 1.02, 1.20, 1.36, 1.52)):
        ball(.02 * (i == 0), -.122, z, .030, dark(), (1, .4, 1))
        ring(0, -.125, z, .034, .005, c, rx=90)
    slab(rrect(.10, .13, .01, 0, 2.06), .06, dark(), .004, y=-.13)
    slab([(-.05, 2.0), (.05, 2.0), (.04, 1.90), (-.04, 1.90)], .03, b, .004, y=-.148)
    cyan = neon("#ffcf8a", 4)
    for x, z, s in ((.44, 1.9, 1), (.74, 2.24, .8), (-.42, 1.5, .7)):
        with at(x, -.1, z, s=s):
            ball(0, 0, 0, .075, cyan, (1.25, .5, .9), ry=-20)
            tube([(.08, 0, .02), (.08, 0, .36)], .015, cyan)
            tube([(.08, 0, .36), (.18, 0, .30), (.20, 0, .20)], [.026, .018, .008], cyan)
    return {"turn": -16, "lean": 18, "size": 2.3, "float": .05}


def m09():
    k, d = plastic("#22242c", .32), plastic("#343743", .4)
    with at(0, 0, 1.14, rx=-8):
        slab(rrect(1.36, 2.24, .12), .20, k, .04)
        slab(rrect(1.16, .44, .04, 0, .74), .03, mat("#b9cba0", .2, coat=1), .008, y=-.10)
        words("0.7734", .40, mat("#1b2416", .5), .10, -.122, .74, .003, "BarlowCondensed-Bold")
        slab(rrect(.40, .12, .01, .36, 1.02), .02, mat("#1a1020", .1, coat=1), .004, y=-.10)
        words("SOLAR, SORT OF", .055, mat("#c8ccd6", .4), -.30, -.105, 1.02, .003)
        keys = ("C", "\u00f7", "\u00d7", "\u2212", "7", "8", "9", "+", "4", "5", "6", "%", "1", "2", "3", "=", "0", ".", "\u00b1", "=")
        for i, n in enumerate(keys):
            x, z = -.435 + (i % 4) * .29, .34 - (i // 4) * .30
            color = plastic("#e0542a", .3) if n == "C" else plastic("#e8a02a", .3) if i % 4 == 3 else d
            slab(rrect(.23, .21, .05, x, z), .09, color, .022, y=-.11)
            words(n, .14, mat("#f6f6f2", .4), x, -.160, z, .003)
        tape = mat("#f2e6c2", .7)
        with at(.26, -.11, -1.02, ry=-5):
            box(0, 0, -.08, .62, .010, .17, tape, .002)
            words("DANA", .16, mat("#20242e", .7), 0, -.010, 0, .003, "Kalam-Regular")
    return {"turn": -22, "size": 2.2, "float": .04}


def m10():
    f, b = mat("#5a4636", .92, bump=.35, grain=50, sheen=.8, second="#4a382a", stretch=(1, 1, 1)), mat("#1d1712", .5, sheen=.6)
    def crown(u, v):
        a = u * TAU
        r = .60 * (1 - .10 * v) * (1 - max(0, v - .78) / .22 * .98) if v > .78 else .60 * (1 - .10 * v)
        x, y = r * 1.12 * math.cos(a), r * .94 * math.sin(a)
        z = .12 + .98 * min(v / .78, 1) + .06 * math.sin(min(1, max(0, v - .78) / .22) * math.pi / 2)
        top = max(0, (z - .75) / .4)
        z -= .24 * math.exp(-(x / .17) ** 2) * (1 if v > .70 else 0) * min(1, (v - .70) / .12 if v > .70 else 0)
        for k in (-1, 1):
            d = math.hypot((x - .32 * k) / .20, (y + .50) / .24)
            y += .20 * top * math.exp(-d * d)
        return x, y, z
    sheet(crown, f, 120, 70, .02)
    def brim(u, v):
        a = u * TAU
        r = .59 + .48 * v
        return r * 1.10 * math.cos(a), r * .94 * math.sin(a), .12 - .02 * v + .20 * v * v * abs(math.cos(a)) ** 2.5 - .10 * v * max(0, -math.sin(a))
    sheet(brim, f, 120, 20, .03)
    tube([brim(i / 96, 1) for i in range(97)], .022, b, smooth=False)
    def band(u, v):
        a = u * TAU
        return .612 * 1.12 * math.cos(a), .612 * .94 * math.sin(a), .13 + .22 * v
    sheet(band, b, 96, 3, .012)
    with at(.60, -.30, .24, rz=62):
        for k in (-1, 1):
            puff([(0, 0), (.20 * k, .10), (.22 * k, -.10)][::k], .05, b, smooth=False)
        box(0, -.02, -.06, .06, .05, .12, b, .01)
    with at(.52, -.32, .30, rz=52, ry=24, rx=-8):
        sheet(lambda u, v: ((u - .5) * .20 * math.sin(math.pi * min(1, .1 + v * .9)) ** .6, .06 * v * v, v * .95), mat("#c8502a", .6, second="#2c5a6a", stretch=(1, 1, 3)), 6, 30, .008)
    return {"turn": -16, "size": 2.15, "float": .12}


def m11():
    codes = ("#c84a32", "#e6a83a", "#2f7f86", "#efe2c4", "#6a3f78")
    yarns = [knit(c) for c in codes]
    def wrap(u, v):
        a = -.6 + u * TAU * 1.95
        r = .52 + .06 * math.sin(a * 3) + .05 * u
        z = 1.62 + .28 * (u - .5) + .10 * math.sin(a * 2 + 1)
        lean = (v - .5)
        return (r + .10 * math.cos(lean * 3)) * math.cos(a), (r * .84 + .10 * math.cos(lean * 3)) * math.sin(a), z + lean * .52
    n = 22
    for i in range(n):
        sheet(wrap, yarns[(i * 3) % 5], 10, 12, .09, u=(i / n, (i + 1) / n))
    for side, x, long_ in ((0, -.16, 1.55), (1, .30, 1.25)):
        def tail(u, v, x=x, long_=long_, side=side):
            return x + (u - .5) * .50 + .05 * math.sin(v * 5 + side * 2), -.62 - .06 * math.sin(v * 4 + side) - .03 * math.cos((u - .5) * 6) - .06 * side, 1.62 - long_ * v
        for i in range(8):
            sheet(tail, yarns[(i * 3 + side) % 5], 12, 6, .09, v=(i / 8, (i + 1) / 8))
        for k in range(10):
            a = tail(.05 + k * .10, 1)
            tube([a, (a[0] + .01, a[1] - .01, a[2] - .10), (a[0] + .03 * math.sin(k), a[1], a[2] - .22)], .024, yarns[(k + side) % 5])
    return {"turn": -12, "size": 2.25, "float": .04}


def m12():
    r, k, w = mat("#e02c22", .10, coat=1, wear=.3), rubber("#1c1a1e"), mat("#f7f3e8", .3, coat=.6)
    leg = [(0, 0, 1.75), (0, 0, 1.2), (.0, 0, .75), (.03, 0, .42)]
    tube(leg, [.44, .42, .39, .42], r)
    ball(.03, 0, .40, .42, r, (1.02, 1.0, .92))
    ball(.42, 0, .32, .38, r, (1.25, .98, .80))
    ball(.72, 0, .27, .34, r, (1.0, 1.0, .78))
    sole = [(x + .33, z) for x, z in circle(.80, 0, 0, 48, 1.0, .50)]
    loft(sole, [(0, 1, 1), (.10, 1.0, 1.0), (.15, .97, .96)], k, .01)
    for i in range(12):
        box(-.36 + i * .125, 0, -.02, .06, .74 - abs(i - 5.5) * .04, .05, k, .008)
    lathe([(.455, 1.64), (.465, 1.78), (.43, 1.80), (.40, 1.74)], w, thick=.02)
    lathe([(0, 1.45), (.41, 1.45)], dark())
    for k_ in (-1, 1):
        tube([(-.02, .44 * k_, 1.66), (-.02, .47 * k_, 1.94), (.04, .47 * k_, 2.02), (.16, .47 * k_, 1.94), (.18, .43 * k_, 1.66)], .035, w)
    slab(star(5, .20, .085, .02, 1.18), .03, mat("#ffd23a", .25, coat=1), .008, y=-.425)
    p = mat("#bfe4ff", .02, glass=1, ior=1.33)
    ball(.5, -.62, .0, .36, p, (1.5, .7, .07))
    for x, y, z in ((1.12, -.52, .22), (1.0, -.7, .36), (-.42, -.6, .20)):
        ball(x, y, z, .035, p, (1, 1, 1.4))
    return {"turn": -28, "size": 2.2}


def m13():
    c, y, o = mat("#1c3a6e", .45, wear=.3, sheen=.4, second="#16305c", stretch=(1, 1, 1)), mat("#f7c61e", .18, coat=1), mat("#ff7a14", .18, coat=1)
    def furl(u, v):
        a = u * TAU
        pleat = abs((u * 8) % 1 - .5) * 2
        r = (.05 + .26 * v ** .9 * (1 - .28 * max(0, v - .82) / .18)) * (.72 + .36 * pleat)
        t = a + v * 1.1
        return r * math.cos(t), r * math.sin(t), .16 + 1.36 * v
    sheet(furl, c, 160, 30, .01)
    cyl(0, 0, -.06, .022, .30, steel())
    ring(0, 0, 1.06, .245, .035, mat("#122648", .4), rx=8)
    ball(.0, -.262, 1.05, .04, brass())
    cyl(0, 0, 1.46, .038, .30, steel())
    lathe([(.05, 1.70), (.10, 1.72), (.10, 1.80), (.07, 1.84)], brass())
    tube([(0, 0, 1.80), (-.03, 0, 1.98), (-.02, 0, 2.14)], [.10, .11, .15], y)
    ball(.02, 0, 2.30, .26, y, (1.08, .92, .98))
    ball(.06, 0, 2.52, .07, y, (1.2, .7, .9))
    puff([(.18, 2.33), (.44, 2.32), (.62, 2.26), (.60, 2.21), (.40, 2.17), (.18, 2.17)], .28, o)
    tube([(.20, -.12, 2.24), (.42, -.13, 2.235), (.60, -.05, 2.235)], .008, mat("#a8440a", .4))
    for k in (-1, 1):
        ball(.13, .215 * k, 2.37, .052, mat("#0c0c10", .05, coat=1), (1, .5, 1.1))
        ball(.115, .238 * k, 2.39, .015, neon("#ffffff", 3))
        tube([(.04, .20 * k, 2.45), (.13, .215 * k, 2.475), (.21, .18 * k, 2.44)], .012, mat("#8a5a0a", .4))
    ring(0, 0, 1.92, .125, .035, mat("#c8281e", .3), ry=-6)
    return {"turn": -20, "lean": 5, "size": 2.35, "float": .02}


def m14():
    d, st = cloth("#33568a", "#27446e"), mat("#e8a03a", .6)
    s = steel()
    puff([(-.62, .02), (.62, .02), (.66, .62), (.62, 1.32), (.50, 1.62), (.22, 1.78), (-.22, 1.78), (-.50, 1.62), (-.62, 1.32), (-.66, .62)], .52, d, smooth=False, power=.45)
    for k in (-1, 1):
        tube([(.50 * k, 0, 1.52), (.78 * k, -.03, 1.12), (.88 * k, -.10, .64), (.86 * k, -.20, .20)], [.20, .185, .165, .15], d)
        tube([(.875 * k, -.18, .30), (.862 * k, -.21, .12)], .172, cloth("#2b4a78"), smooth=False)
        with at(.15 * k, -.24, 1.74, ry=26 * k, rx=-14):
            puff([(-.20, -.18), (.20, -.18), (.16, .16), (-.16, .16)], .10, cloth("#2b4a78"), smooth=False)
        slab(rrect(.40, .42, .04, .33 * k, 1.05), .03, cloth("#2f5082"), .01, y=-.265)
        slab([(.13 * k, 1.28), (.53 * k, 1.28), (.53 * k, 1.16), (.33 * k, 1.09), (.13 * k, 1.16)][::k], .04, cloth("#2b4a78"), .008, y=-.285)
        ball(.33 * k, -.31, 1.15, .028, brass(), (1, .6, 1))
        for x in (.14, .52):
            box(x * k, -.283, .85, .008, .006, .30, st, 0)
    box(0, -.268, .04, .15, .03, 1.60, cloth("#2b4a78"), .01)
    for i in range(6):
        ball(0, -.292, .16 + i * .26, .034, brass(), (1, .6, 1))
    box(0, -.05, -.02, 1.28, .50, .15, cloth("#2b4a78"), .04)
    with at(.36, -.30, 1.30, ry=-14):
        sheet(lambda u, v: ((u - .5) * .36, .015 * math.sin(u * 7) - .02 * v, -.12 + .42 * v), mat("#7fbf86", .5, second="#5aa066", stretch=(4, 4, 4)), 16, 8, .008)
        words("$5", .19, mat("#14502c", .5), 0, -.035, .16, .004, "YoungSerif-Regular")
    tube([(-.36, 0, 1.68), (0, 0, 1.92), (.36, 0, 1.68)], .035, wood("#b27a44", "#7a4a24", "x"), smooth=False)
    tube([(0, 0, 1.90), (0, 0, 2.05), (.10, 0, 2.12), (.12, 0, 2.24), (.0, 0, 2.32), (-.10, 0, 2.24)], .022, s)
    return {"turn": -16, "size": 2.25, "float": .06}


def m15():
    b, g = mat("#26232c", .2, coat=.8), mat("#17151b", .3)
    with at(0, 0, .86, rx=-6):
        slab(rrect(2.2, 1.40, .07), .22, b, .03, holes=[circle(.135, -.44, .04, 28), circle(.135, .44, .04, 28)])
        slab(rrect(1.92, .92, .08, 0, .12), .02, paper("#efe4cb"), .005, y=-.112, holes=[rrect(1.24, .34, .16, 0, .04)])
        slab(rrect(1.92, .13, .02, 0, .46), .012, mat("#d8502e", .5), .002, y=-.120)
        slab(rrect(1.92, .05, .01, 0, .35), .012, mat("#e8a83a", .5), .002, y=-.120)
        for i in range(2):
            box(0, -.122, .235 - i * .001 - .0, 1.70, .004, .008, mat("#9a8a70", .6), 0)
        words("A", .15, mat("#1c1a20", .5), -.82, -.125, .04, .004, "BigShouldersDisplay-ExtraBold")
        box(0, -.02, -.10, .56, .10, .28, mat("#0a090c", .1, coat=1), .01)
        for k in (-1, 1):
            with at(.44 * k, -.05, .04):
                ring(0, 0, 0, .135, .030, mat("#f4f0e6", .3), rx=90)
                for i in range(6):
                    with at(ry=60 * i):
                        box(0, 0, .085, .035, .06, .045, mat("#f4f0e6", .3), .004)
        disc(-.44, .04, .30, .05, mat("#3a2016", .25, .3), y=.02)
        slab([(-.78, -.70), (.78, -.70), (.66, -.40), (-.66, -.40)], .30, b, .02)
        for x in (-.50, .50):
            disc(x, -.56, .06, .31, dark())
        for x, z in ((-1.02, .62), (1.02, .62), (-1.02, -.62), (1.02, -.62), (0, -.50)):
            disc(x, z, .038, .24 if z != -.50 else .32, steel())
            box(x, -.125 if z != -.50 else -.163, z - .006, .055, .004, .012, dark(), 0)
        t = mat("#4a2a1c", .2, .4, coat=1)
        sheet(lambda u, v: (.10 + .9 * u + .15 * math.sin(u * 8), -.22 - .5 * u + .1 * math.cos(u * 9), -.74 + .02 + .10 * math.sin(u * 11) * (1 - u) + .06 * v), t, 80, 2, .003)
    return {"turn": -20, "size": 2.2}


def m16():
    lathe_ = None
    ball(0, 0, 1.0, 1.0, mat("#e4fbf2", .0, glass=1, ior=1.46))
    for i, code in enumerate(("#ff5a2a", "#ffd23a", "#2ad4c0")):
        def vane(u, v, i=i):
            a = i * TAU / 3 + v * 2.2
            r = (u) * .52 * math.sin(math.pi * v) ** .8
            z = -.74 + 1.48 * v
            return r * math.cos(a), r * math.sin(a), 1.0 + z
        with at(0, 0, 0):
            sheet(vane, mat(code, .3, glow=.7), 24, 60, .035)
    for x, y, r, c in ((.95, -.72, .26, "#3a7be0"), (-.98, -.66, .20, "#e23b7a")):
        ball(x, y, r, r, mat("#eefaff", .0, glass=1, ior=1.46))
        def inner(u, v, x=x, y=y, r=r):
            a = v * 2.4
            return x + (u - .5) * r * 1.1 * math.sin(math.pi * v) * math.cos(a), y + (u - .5) * r * 1.1 * math.sin(math.pi * v) * math.sin(a), r + (v - .5) * r * 1.5
        sheet(inner, mat(c, .3, glow=.7), 10, 24, .02)
    return {"turn": 0, "size": 2.1}


def m17():
    w = mat("#f6f3ea", .5, coat=.3)
    fur, ink_, pink = mat("#d08a44", .8, sheen=.6), mat("#17131a", .3), mat("#ff7a90", .4)
    with at(0, 0, 0, rx=-8):
        slab(rrect(1.72, 2.08, .03, 0, 1.05), .05, w, .008)
        slab(rrect(1.46, 1.44, .01, 0, 1.24), .012, mat("#4aa0d8", .3, coat=.8, second="#9ad4ee", stretch=(.4, .4, 2.4)), .002, y=-.028)
        slab([(-.73, .52), (.73, .52), (.73, .86), (.3, .94), (-.2, .84), (-.73, .92)], .014, mat("#4f9a4a", .6), .002, y=-.032)
        with at(0, -.04, 0):
            ball(0, .06, .72, .36, fur, (1.1, .28, .85))
            ball(0, 0, 1.24, .40, fur, (.96, .34, .98))
            ball(0, -.08, 1.08, .22, mat("#f6e2c0", .8), (1.1, .5, .82))
            for k in (-1, 1):
                ball(.38 * k, -.02, 1.30, .22, mat("#7a4420", .8, sheen=.6), (.52, .4, 1.35), ry=-14 * k)
                ball(.15 * k, -.14, 1.32, .046, ink_)
                ball(.135 * k, -.18, 1.335, .012, neon("#ffffff", 3))
            ball(0, -.20, 1.17, .070, ink_, (1.3, .7, .9))
            tube([(-.14, -.17, 1.06), (-.06, -.20, 1.01), (0, -.20, 1.07), (.06, -.20, 1.01), (.14, -.17, 1.06)], .012, ink_)
            ball(0, -.17, .97, .062, pink, (.9, .5, 1.3))
        words("good dog", .24, mat("#2a2a34", .6), 0, -.032, .26, .004, "Kalam-Regular")
        with at(0, -.03, 2.02, ry=6):
            box(0, 0, -.12, .52, .012, .24, mat("#f2dc9a", .5, glass=.3), .002)
    return {"turn": -18, "lean": -4, "size": 2.2}


def m18():
    r, w, g, k = mat("#a01424", .10, .1, coat=1, second="#d8344a", stretch=(2.4, 2.4, 2.4)), mat("#f7f3e6", .2, coat=.8), gold(), mat("#101014", .15, coat=1)
    with at(0, 0, .82):
        for side in (-1, 1):
            with at(.80 * side, 0, 0, ry=11 * side):
                box(0, 0, -.76, .44, .78, 1.52, r, .07)
                for z in (-.70, .62):
                    box(0, 0, z, .46, .80, .05, g, .01)
        n = 14
        for i in range(n):
            t = i / n
            x = -.56 + 1.12 * t
            rows = []
            fan = lambda s, x=x: (x + .040, s)
            tall = .70 + .05 * math.cos((t - .5) * 5)
            up = .10 * (1 - (2 * t - 1) ** 2)
            with at(x + .04, 0, up, ry=(t - .5) * 22):
                for j, (a, m) in enumerate(((.0, "#1a1218"), (.04, "#c8a040"))):
                    box(a, 0, -tall, .036, .70 if j == 0 else .74, tall * 2, mat(m, .4, .6 if j else 0), .008)
        with at(.80, 0, 0, ry=11):
            for i in range(11):
                box(.02 + .0, -.42, -.66 + i * .115, .34, .07, .105, w, .012)
            for i in (0, 1, 3, 4, 5, 7, 8):
                box(-.06, -.46, -.60 + i * .115 + .012, .18, .05, .07, k, .010)
        with at(-.80, 0, 0, ry=-11):
            for a in range(8):
                for b in range(3):
                    ball(-.10 + b * .10, -.395, -.54 + a * .15, .034, w if (a + b) % 3 else k, (1, .7, 1))
    tube([(-.98, -.30, 1.5), (-1.24, -.52, 1.0), (-1.16, -.56, .4), (-.92, -.46, .12)], .035, leather("#3a1c10"))
    return {"turn": -16, "size": 2.25}


def m19():
    ball(0, 0, 1.0, 1.0, mat("#1a2a8a", .04, .15, coat=1, second="#c02a9a", stretch=(.9, .9, 1.6)))
    def on(a, h, out=1.0):
        a, h = math.radians(a), math.radians(h)
        return out * math.cos(h) * math.sin(a), -out * math.cos(h) * math.cos(a), 1 + out * math.sin(h)
    for a, h, r in ((-12, 62, .10), (12, 62, .10), (0, 36, .125)):
        p = Vector(on(a, h, .985))
        out = (p - Vector((0, 0, 1))).normalized().to_track_quat("Z", "Y").to_euler()
        with at(p.x, p.y, p.z, *[math.degrees(e) for e in out]):
            lathe([(0, -.02), (r, -.02), (r, .012), (r * 1.06, .016)], dark(), sides=40)
            ring(0, 0, .012, r * 1.05, .012, mat("#0b0d20", .1, coat=1))
    for n, a in zip("RICK", (-24, -7, 9, 27)):
        x, y, z = on(a, -6, 1.012)
        words(n, .42, mat("#ffc64a", .25, .6, glow=.35), x, y, z, .018, "BigShouldersDisplay-ExtraBold", rz=a, rx=-6)
    lathe([(.30, 0), (.42, .02), (.46, .10), (.42, .13)], brass(), thick=.03)
    return {"turn": -4, "size": 2.1}


def m20():
    p, r, b = mat("#f2c24a", .65, wear=.1), mat("#c8281e", .6), mat("#23232c", .7)
    def slip(u, v):
        return (u - .5) * .98, .10 * math.sin(v * 4.2), 2.3 * v
    sheet(slip, p, 20, 60, .012)
    sheet(slip, r, 20, 6, .003, u=(0, 1), v=(.84, .985), lift=.010)
    def note(text, size, m, u, v, face="BarlowCondensed-Bold", wide=None):
        x, y, z = slip(u, v)
        tilt = math.degrees(math.atan2(slip(u, v + .01)[1] - slip(u, v - .01)[1], 2.3 * .02))
        words(text, size, m, x, y - .016, z, .003, face, rx=-tilt, wide=wide)
    note("TRANSFER", .24, mat("#fff4dc", .6), .5, .915, "BigShouldersDisplay-ExtraBold", .84)
    note("NIGHT BUS", .13, b, .5, .79)
    note("99", .52, r, .5, .64, "BigShouldersDisplay-ExtraBold")
    note("EXPIRES", .10, b, .5, .50)
    for i in range(6):
        for k in range(4):
            u, v = .16 + k * .225, .435 - i * .055
            note(str(i * 4 + k + 1), .085, b, u, v)
            if (i, k) in ((1, 2), (4, 0), (3, 3)):
                x, y, z = slip(u, v)
                disc(x, z, .056, .03, dark(), y=y - .003, bevel=.002)
    note("NO REFUNDS. NO REGRETS.", .062, b, .5, .055)
    rng = random.Random(20)
    for _ in range(14):
        ball(rng.uniform(-.7, .7), rng.uniform(-.8, -.3), .01, .035, p, (1, 1, .15))
    return {"turn": -24, "lean": 7, "size": 2.3, "float": .05}


def m21():
    c, p = mat("#7a1420", .4, coat=.4), paper("#eadcb8")
    with at(0, 0, 0, rx=-7):
        box(0, .0, .03, 1.34, .30, 2.0, p, .01)
        for i in range(20):
            box(.672, -.14 + i * .0148, .04, .006, .003, 1.98, mat("#b59a6c", .9), 0)
        box(0, -.165, 0, 1.42, .02, 2.06, c, .004)
        box(0, .165, 0, 1.42, .02, 2.06, c, .004)
        box(-.70, 0, 0, .03, .35, 2.06, c, .01)
        y = -.178
        words("WHO", .46, mat("#f6e4b8", .4), 0, y, 1.72, .006, "BigShouldersDisplay-ExtraBold")
        words("DID IT", .40, mat("#f6e4b8", .4), 0, y, 1.38, .006, "BigShouldersDisplay-ExtraBold", wide=1.16)
        with at(0, y - .015, .72, ry=24):
            slab([(-.045, -.42), (0, -.52), (.045, -.42), (.05, .14), (-.05, .14)], .02, steel("#e4e9ee", .15), .006)
            slab(rrect(.28, .05, .02, 0, .16), .04, gold(), .008)
            slab(rrect(.07, .26, .02, 0, .31), .04, mat("#17131a", .3), .010)
            ball(0, 0, .47, .05, gold())
        for x, z, s in ((-.20, .34, 1), (-.10, .24, .6), (-.30, .26, .45)):
            ball(x, y - .004, z, .06 * s, mat("#ff2a2a", .1, coat=1), (1, .25, 1.25))
        words("A NOVEL, MOSTLY", .10, mat("#f6e4b8", .5), 0, y, .12, .003)
    def torn(u, v):
        return .30 + (u - .5) * .9 + .06 * math.sin(v * 17), -.75 - .22 * v + .05 * math.sin(u * 7), .02 + .10 * math.sin(u * 4 + v * 2) * v
    sheet(lambda u, v: (.42 + (u - .5) * .74, -.62 - .52 * v, .03 + .10 * abs(math.sin(u * 3.4 + v)) * v), p, 24, 24, .008)
    for i in range(6):
        sheet(lambda u, v: (.42 + (u - .5) * .74, -.62 - .52 * v, .03 + .10 * abs(math.sin(u * 3.4 + v)) * v), mat("#5a4a3a", .8), 14, 1, .002, u=(.12, .88 - .1 * (i % 3)), v=(.14 + i * .13, .165 + i * .13), lift=-.010)
    return {"turn": -24, "size": 2.25}


def m22():
    f = mat("#a86a36", .95, bump=1, grain=22, sheen=1, second="#8a5228", stretch=(2, 2, 2))
    pale, k, r = mat("#e0b884", .95, bump=.8, grain=26, sheen=1), mat("#0d0c10", .06, coat=1), mat("#c8281e", .5, sheen=.5)
    ball(0, 0, .62, .52, f, (1, .84, 1.08))
    ball(0, -.30, .60, .32, pale, (1, .5, 1.15))
    ball(0, -.02, 1.46, .48, f, (1.06, .92, .94))
    ball(0, -.40, 1.34, .20, pale, (1.15, .8, .85))
    ball(0, -.55, 1.40, .062, k, (1.3, .8, .9))
    tube([(0, -.56, 1.35), (0, -.565, 1.28)], .010, k)
    tube([(-.09, -.53, 1.26), (0, -.565, 1.225), (.09, -.53, 1.26)], .010, k)
    for s in (-1, 1):
        ball(.36 * s, .02, 1.84, .18, f, (1, .55, 1))
        ball(.36 * s, -.06, 1.83, .11, pale, (1, .5, 1))
        ball(.17 * s, -.42, 1.52, .052, k)
        ball(.155 * s, -.465, 1.545, .013, neon("#ffffff", 3))
        with at(.50 * s, -.08, .92, ry=42 * s, rx=18):
            ball(0, 0, -.22, .19, f, (.86, .86, 1.75))
        with at(.32 * s, -.44, .20, rx=72, rz=-14 * s):
            ball(0, 0, .0, .22, f, (.95, .95, 1.6))
        ball(.36 * s, -.80, .24, .15, pale, (1, .32, 1.1))
    for s in (-1, 1):
        with at(0, -.44, 1.02):
            puff([(0, 0), (.24 * s, .12), (.26 * s, -.11)][::s], .12, r, smooth=False)
    ball(0, -.48, 1.02, .06, r)
    tube([(-.46, -.40, .74), (-.60, -.55, .62)], .008, mat("#eeeeee", .6))
    with at(-.62, -.62, .42, rx=-10, ry=12, rz=-14):
        slab([(-.15, -.24), (.15, -.24), (.15, .14), (.08, .22), (-.08, .22), (-.15, .14)], .015, paper("#f2dca4"), .003)
        words("GATE", .085, dark(), 0, -.012, .06, .003)
        words("???", .15, r, 0, -.012, -.09, .003, "BigShouldersDisplay-ExtraBold")
    return {"turn": -14, "size": 2.25}


def m23():
    l, d, b = leather("#8a4a22"), leather("#4a2410"), brass()
    hum = mat("#b070ff", .3, glow=6)
    with at(0, 0, 0):
        slab(rrect(2.05, 1.36, .12, 0, .72), .30, l, .05, y=-.17)
        slab(rrect(2.05, 1.36, .12, 0, .72), .30, l, .05, y=.17)
        slab(rrect(2.0, 1.31, .10, 0, .72), .10, hum, .01)
        for y in (-.026, .026):
            ring_ = rrect(2.07, 1.38, .13, 0, .72)
            tube([(x, y * 1.3, z) for x, z in ring_], .018, b, loop=True, smooth=False)
    for x in (-.62, .62):
        for y in (-.17, .17):
            slab(rrect(.15, 1.40, .03, x, .72), .33, d, .02, y=y * 1.02)
        slab(rrect(.21, .19, .02, x, .92), .03, b, .008, y=-.345, holes=[rrect(.13, .11, .01, x, .92)])
    for x in (-.96, .96):
        for z in (.12, 1.32):
            slab(rrect(.22, .22, .06, x, z), .33, b, .03, y=-.17)
    for x in (-.28, .28):
        box(x, -.33, .98, .16, .05, .12, b, .015)
    tube([(-.26, 0, 1.40), (-.24, 0, 1.52), (-.14, 0, 1.58), (.14, 0, 1.58), (.24, 0, 1.52), (.26, 0, 1.40)], .055, d)
    slab(circle(.20, -.14, .52, 40), .012, mat("#2a7f86", .5), .002, y=-.33)
    words("NOWHERE", .085, mat("#f6ead0", .5), -.14, -.340, .52, .003)
    with at(.26, -.332, .46, ry=-12):
        slab(rrect(.34, .24, .02), .012, mat("#e8b83a", .5), .002)
        words("B FLAT", .10, mat("#5a1a14", .5), 0, -.010, 0, .003, "BigShouldersDisplay-ExtraBold")
    for i, r in enumerate((.24, .40, .56)):
        for s in (-1, 1):
            tube([(s * (1.06 + r * .55 * math.cos(t)), -.02, .72 + r * math.sin(t)) for t in [math.radians(a) for a in range(-46, 47, 8)]], .012, hum)
    return {"turn": -18, "size": 2.25}


def m24():
    w, g = wood("#5a2c18", "#2e140a", "x"), glass()
    lathe([(0, 0), (.80, 0), (.84, .04), (.80, .14), (.70, .20), (.68, .32), (.74, .38), (.74, .44), (0, .44)], w)
    ring(0, 0, .43, .70, .03, gold())
    slab(rrect(.62, .15, .03, 0, .10 + .03), .03, brass(), .008, y=-.80)
    words("A VERY SMALL STORM", .06, dark(), 0, -.82, .13, .003, wide=.54)
    ball(0, 0, 1.22, .92, glass("#f4fbff", .0))
    snow = mat("#f8fbff", .8, soft=.5)
    ball(0, 0, .66, .68, snow, (1, 1, .30))
    box(-.10, .05, .78, .42, .36, .30, mat("#c23a2a", .6), .01)
    with at(-.10, .05, 1.08):
        with at(rz=90):
            slab([(-.25, 0), (.25, 0), (0, .27)], .50, mat("#3a2a30", .6), .01)
        with at(0, 0, .035, rz=90):
            slab([(-.25, .0), (.0, .27), (.25, .0), (.25, .05), (0, .32), (-.25, .05)], .52, snow, .008)
    box(.06, .10, 1.18, .08, .08, .24, mat("#8a3a2a", .7), .005)
    glow_ = neon("#ffce6a", 9)
    box(-.20, -.135, .90, .08, .01, .09, glow_, 0)
    box(.02, -.135, .90, .08, .01, .09, glow_, 0)
    box(-.09, -.135, .78, .08, .01, .15, mat("#3a1c10", .6), 0)
    for x, y, s in ((.36, -.06, 1.0), (-.48, .0, .8), (.22, .34, 1.15), (.50, .20, .7)):
        cyl(x, y, .76, .028 * s, .14, mat("#4a2a18", .8))
        for i in range(3):
            cyl(x, y, .84 + i * .125 * s, .155 * s * (1 - i * .24), .20 * s, mat("#1c6a48", .6), top=.0, sides=18)
            cyl(x, y, .905 + i * .125 * s, .115 * s * (1 - i * .24), .13 * s, snow, top=.0, sides=18)
    rng = random.Random(24)
    for _ in range(170):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * .82 * rng.random() ** .4
        if d.z > -.45:
            ball(d.x, d.y, 1.22 + d.z, rng.uniform(.010, .022), snow)
    return {"turn": -8, "size": 2.25}


def m25():
    g = mat("#e89a18", .34, .92, bump=.9, grain=34)
    house.sock(g, mat("#fff0c0", .4, .5, bump=.9, grain=34), mat("#b8680c", .34, .92, bump=.9, grain=34), bend=-1)
    for x, z, s in ((.62, 2.0, 1), (.86, 1.35, .6), (-1.12, 1.3, .8), (-.72, 2.2, .55)):
        with at(x, -.2, z, s=s):
            slab(star(4, .20, .045), .03, neon("#fff0b8", 5), .005)
    return {"turn": 10, "lean": 8, "size": 2.2, "float": .16}
