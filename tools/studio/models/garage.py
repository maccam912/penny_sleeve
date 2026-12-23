from kit import *


def thread(r, low, high, pitch, thick, material):
    helix(0, 0, low, r, high - low, (high - low) / pitch, thick, material)


def m00():
    s = mat("#a9b0b6", .32, 1, wear=.5, bump=.15, grain=12, second="#8a6a4e", stretch=(2, 2, 2))
    tube([(0, 0, 0), (.02, 0, .30), (.04, 0, .8), (-.10, 0, 1.25), (-.42, 0, 1.62), (-.60, 0, 2.05)], [.004, .10, .105, .105, .105, .105], s)
    with at(-.60, 0, 2.05, ry=-20):
        lathe([(0, .0), (.11, .0), (.28, .05), (.29, .10), (.27, .13), (0, .13)], s)
        for h in (-.09, -.16, -.23):
            ring(0, 0, h, .104, .012, s)
    return {"turn": -24, "lean": 8, "size": 2.3, "float": .08}


def m01():
    s, bright = mat("#b7a077", .30, 1, wear=.5, bump=.12, grain=10), steel("#e6dcc4", .14)
    with at(0, 0, 1.1, rx=52, ry=0, rz=26):
        lathe([(0, -1.35), (.05, -1.30), (.20, -.95), (.21, .20), (.24, .28), (.56, .60), (.58, .66), (.50, .74), (.30, .78), (0, .79)], s)
        thread(.215, -1.0, .14, .13, .036, s)
        for a in (0, 90):
            with at(0, 0, .775, rz=a):
                box(0, 0, -.045, .70, .13, .055, dark(), .02)
        ball(0, 0, .76, .19, dark(), (1, 1, .22))
        for a, r in ((20, .30), (75, .24), (130, .33), (200, .27), (260, .32), (320, .25)):
            with at(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), .775, rz=a + 70, ry=8):
                box(0, 0, 0, .17, .022, .016, bright, .004)
    return {"turn": 0, "size": 2.25, "float": .05}


def m02():
    y, k, s = paint("#f0b414", .22), rubber("#17171a"), steel()
    slab([(-.75, 0), (.72, 0), (.82, .10), (.82, 1.05), (.62, 1.40), (.20, 1.52), (-.45, 1.50), (-.80, 1.20), (-.86, .6), (-.84, .10)], .74, y, .09)
    slab([(-.80, -.02), (.80, -.02), (.80, .16), (.3, .20), (-.3, .20), (-.88, .16)], .80, k, .05)
    slab([(-.9, .5), (-.70, .5), (-.64, 1.15), (-.40, 1.44), (-.46, 1.56), (-.88, 1.24)], .80, k, .05)
    disc(-.02, .84, .48, .06, k, y=-.38)
    disc(-.02, .84, .40, .05, chrome(), y=-.41)
    words("16", .44, k, -.02, -.44, .86, .012)
    words("FEET", .13, k, -.02, -.44, .60, .012)
    tape = lambda u, v: (.80 + 1.10 * u, (v - .5) * .42, .15 + .035 * (1 - (2 * v - 1) ** 2) * -1 + .06 * u - .05 * u * u)
    sheet(tape, mat("#ffd84a", .3, coat=.5), 30, 8, .012)
    for i in range(1, 22):
        u = i / 22
        sheet(tape, dark(), 1, 6, .004, u=(u - .004, u + .004), v=(0, .55 if i % 4 == 0 else .28), lift=.010)
    box(1.91, 0, .02, .02, .34, .20, s, .006)
    box(.62, 0, 1.38, .30, .30, .14, mat("#d8361e", .3), .04, ry=30)
    return {"turn": -28, "size": 2.15}


def m03():
    g, s = mat("#2f6473", .42, .2, coat=.3, wear=.5, bump=.25, grain=16, second="#24424c", stretch=(2, 2, 2)), steel("#c9cdd2", .2)
    lathe([(0, 0), (.72, 0), (.74, .05), (.70, .14), (.46, .20), (.40, .30), (.42, .36), (0, .36)], g)
    for a in range(4):
        cyl(.58 * math.cos(a * TAU / 4 + .6), .58 * math.sin(a * TAU / 4 + .6), .12, .07, .06, s, sides=6)
    box(-.05, 0, .34, 1.15, .54, .42, g, .08)
    box(-.42, 0, .70, .30, .92, .62, g, .06)
    box(-.27, 0, .98, .06, .98, .34, s, .012)
    box(.30, 0, .70, .28, .92, .62, g, .06)
    box(.15, 0, .98, .06, .98, .34, s, .012)
    slab([(-.95, .74), (-.42, .74), (-.42, 1.22), (-.62, 1.28), (-1.0, 1.16)], .40, g, .05)
    box(-.78, 0, 1.14, .36, .34, .10, s, .02)
    cyl(.40, 0, .74, .20, .16, g, axis="x")
    cyl(.40, 0, .74, .075, .72, s, axis="x")
    for i in range(9):
        ring(.56 + i * .05, 0, .74, .076, .014, s, ry=90)
    cyl(1.08, 0, .74, .14, .12, s, axis="x")
    with at(1.14, 0, .74, rx=26):
        cyl(0, 0, -.62, .045, 1.24, s)
        ball(0, 0, .62, .085, s)
        ball(0, 0, -.62, .085, s)
    for z in (1.04, 1.12, 1.20, 1.27):
        box(-.235, -.0, z, .012, .96, .012, dark(), 0)
    return {"turn": -32, "size": 2.15}


def hammer(head, grip, cap):
    loft(circle(1, 0, 0, 32), [(0, .11, .15), (.10, .125, .17), (.7, .095, .135), (1.4, .085, .12), (2.02, .10, .14), (2.10, .10, .14)], grip, .02)
    cyl(0, 0, 2.07, .075, .06, cap)
    with at(0, 0, 1.92):
        box(0, 0, -.17, .30, .28, .34, head, .05)
        cyl(.12, 0, 0, .105, .30, head, axis="x")
        with at(.36, 0, 0, ry=90):
            lathe([(.10, 0), (.19, .06), (.205, .10), (.205, .28), (.18, .31), (0, .32)], head)
        for k in (-1, 1):
            tube([(-.10, .07 * k, .02), (-.36, .09 * k, .06), (-.62, .12 * k, -.03), (-.82, .15 * k, -.22)], [.13, .10, .07, .02], head)


def m04():
    hammer(steel("#c4cad0", .2), wood("#a8683a", "#6b3a1c"), wood("#7a4a28"))
    return {"turn": -22, "lean": -14, "size": 2.3}


def m05():
    w, s = paint("#c7402c", .25), steel("#d4b272", .22)
    rng = random.Random(5)
    slab([(-.09, 0), (.09, 0), (.13, .20), (.09, .55), (.12, .85), (.44, 1.06), (.46, 1.15), (-.46, 1.15), (-.44, 1.06), (-.12, .85), (-.09, .55), (-.13, .20)], .20, w, .07, smooth=True)
    disc(0, .16, .045, .24, dark())
    box(0, 0, 1.10, .96, .26, .34, s, .02)
    for z in (1.16, 1.38):
        box(0, 0, z, .99, .29, .025, s, .008)
    for k in (-1, 1):
        disc(.36 * k, 1.27, .03, .29, brass())
    hair, crust = mat("#2c1c12", .7, bump=.2), mat("#f2ead6", .5, coat=.3, bump=.4, grain=14)
    for _ in range(420):
        x, y = rng.uniform(-.45, .45), rng.uniform(-.11, .11)
        out, top = x * rng.uniform(.0, .42) + rng.uniform(-.05, .05), rng.uniform(2.0, 2.22)
        tube([(x, y, 1.42), (x + out * .4, y * 1.1, 1.75), (x + out, y * 1.5 + rng.uniform(-.05, .05), top)], [.011, .010, .006], hair if rng.random() < .5 else crust, smooth=False)
    puff([(-.44, 1.56), (-.2, 1.66), (.05, 1.55), (.25, 1.68), (.46, 1.58), (.52, 1.95), (.40, 2.10), (.18, 2.02), (0, 2.14), (-.22, 2.02), (-.42, 2.12), (-.54, 1.92)], .25, crust, lumps=.9)
    return {"turn": -20, "lean": 12, "size": 2.3, "float": .06}


def m06():
    s, beige = steel("#c6ccd1", .2), mat("#d9c49c", .22, coat=.8)
    lathe([(0, .02), (.84, .02), (.86, 0), (.88, .03), (.86, .07), (.86, 1.50), (.89, 1.54), (.87, 1.58), (.76, 1.58), (.74, 1.50)], s, thick=.02)
    def band(u, v):
        a = u * TAU
        return .872 * math.cos(a), .872 * math.sin(a), .22 + 1.08 * v
    sheet(band, mat("#f4efe2", .5), 96, 2, .006)
    sheet(band, mat("#23456b", .45), 96, 2, .010, v=(.58, .92))
    words("OLD BEIGE", .30, mat("#f4efe2", .5), 0, -.885, 1.02, .008, wide=.95)
    disc(0, .56, .24, .012, beige, y=-.876)
    lathe([(0, 1.44), (.76, 1.44)], beige)
    rng = random.Random(6)
    for a, n, w in ((-2.25, .62, .07), (-1.86, .20, .06), (-1.5, .16, .075), (-1.12, .22, .055), (-.70, .85, .06), (-2.5, .40, .07), (-2.9, .7, .06), (-.2, .8, .06)):
        x, y = math.cos(a), math.sin(a)
        tube([(.78 * x, .78 * y, 1.56), (.87 * x, .87 * y, 1.60), (.90 * x, .90 * y, 1.50), (.89 * x, .89 * y, 1.56 - n)], [w * 1.2, w, w * .8, w], beige)
        ball(.89 * x, .89 * y, 1.55 - n, w * 1.12, beige, (1, 1, 1.3))
    ring(0, 0, 1.585, .82, .055, beige)
    tube([(.88 * math.cos(t), .30 * math.sin(t), 1.25 + .92 * math.sin(t)) for t in [i * math.pi / 16 for i in range(17)]], .018, s)
    for k in (-1, 1):
        cyl(.86 * k, 0, 1.25, .09, .05, s, axis="x" if k > 0 else "-x")
    ball(.55, -1.0, .0, .26, beige, (1.3, .7, .12))
    return {"turn": -10, "size": 2.2}


def m07():
    o, k = mat("#f0691c", .35, coat=.3, wear=.4), rubber("#1a1a1d")
    rng = random.Random(11)
    path, a = [], 0
    for i in range(46):
        a += TAU / 7.3
        r = .50 + .34 * math.sin(i * 1.7) + rng.uniform(-.08, .08)
        path.append((r * math.cos(a) * 1.25, r * math.sin(a) * .8, .22 + .62 * (.5 + .5 * math.sin(i * 2.3)) + .0065 * i + rng.uniform(-.06, .06)))
    path = [(-1.35, -.62, .10), (-1.05, -.55, .10)] + path + [(.62, -.30, 1.45), (.70, -.42, 1.80)]
    tube(path, .062, o)
    with at(.70, -.42, 1.76, ry=10, rx=8):
        lathe([(.07, 0), (.10, .03), (.17, .16), (.19, .40), (.17, .44), (0, .44)], k)
        for x in (-.07, .07):
            box(x, 0, .43, .022, .07, .22, brass(), .004)
        cyl(0, .09, .43, .026, .20, brass())
    with at(-1.36, -.62, .10, ry=-90):
        lathe([(.07, 0), (.10, .03), (.17, .14), (.19, .38), (0, .38)], k)
    return {"turn": -14, "size": 2.15}


def m08():
    b, y, r = paint("#174a9a", .18), paint("#f4c21a", .22), plastic("#d8261c", .22)
    lathe([(0, 0), (.46, 0), (.50, .02), (.52, .06), (.50, .09), (.50, 1.56), (.52, 1.60), (.50, 1.64), (.36, 1.74), (.22, 1.78), (.20, 1.84)], b)
    for h in (.05, 1.60):
        ring(0, 0, h, .505, .022, steel())
    def band(u, v):
        a = u * TAU
        return .505 * math.cos(a), .505 * math.sin(a), .30 + 1.02 * v + .12 * math.sin(a + 1.2) * (1 - v)
    sheet(band, y, 96, 10, .006)
    words("HUSH", .44, r, 0, -.525, 1.02, .012, "BigShouldersDisplay-ExtraBold", wide=.74)
    words("STOPS SQUEAKS", .13, mat("#10264f", .4), 0, -.525, .72, .006, wide=.68)
    cyl(0, 0, 1.80, .13, .10, plastic("#efefef"))
    lathe([(0, 1.88), (.15, 1.88), (.16, 1.92), (.16, 2.08), (.12, 2.13), (0, 2.13)], r)
    tube([(-.14, 0, 2.02), (-.6, -.02, 2.02), (-1.0, -.03, 2.01)], .022, r)
    mist = mat("#e8f4ff", .2, glass=.6)
    rng = random.Random(8)
    for _ in range(60):
        d = rng.random() ** .7
        ball(-1.03 - d * .42, rng.uniform(-.2, .2) * d, 2.01 + rng.uniform(-.24, .24) * d, rng.uniform(.006, .020), mist)
    return {"turn": -12, "size": 2.25}


def m09():
    y, k = paint("#f2c414", .25), rubber("#1a1a1e")
    with at(0, 0, .95, ry=-31):
        slab(rrect(3.0, .46, .03), .16, y, .02, holes=[rrect(.42, .24, .05, 0, .02), rrect(.62, .20, .09, -.78, 0), rrect(.62, .20, .09, .78, 0), circle(.15, -1.27, 0, 20), circle(.15, 1.27, 0, 20)])
        for z in (-.24, .24):
            box(0, 0, z - .02, 3.02, .30, .04, y, .01)
        for x in (-1.52, 1.52):
            box(x, 0, -.27, .07, .32, .54, k, .02)
        vial = mat("#b8f04a", .04, glass=.8, coat=1)
        cyl(-.19, 0, .06, .078, .38, vial, axis="x")
        for x in (-1.27, 1.27):
            cyl(x, 0, -.13, .07, .26, vial)
        for x in (-.075, .075):
            ring(x, 0, .06, .081, .007, dark(), ry=90)
        ball(.10, -.03, .098, .042, mat("#f8ffe0", .05), (1.6, 1, .8))
    return {"turn": -18, "size": 2.2, "float": .05}


HAND = [(-.42, 0), (.42, 0), (.46, .55), (.72, .74), (.98, 1.08), (.96, 1.26), (.78, 1.28), (.54, 1.08), (.50, 1.20), (.52, 1.72), (.44, 1.86), (.32, 1.82), (.26, 1.42), (.22, 1.42), (.20, 1.98), (.09, 2.10), (-.03, 1.98), (-.05, 1.44), (-.10, 1.44), (-.16, 1.92), (-.28, 2.0), (-.38, 1.88), (-.34, 1.36), (-.38, 1.30), (-.50, 1.60), (-.62, 1.62), (-.68, 1.48), (-.56, 1.0), (-.50, .55)]


def hand(material, flip=1, depth=.42):
    return puff([(x * flip, z) for x, z in HAND][::flip], depth, material, power=.55)


def m10():
    g, palm = cloth("#3f7d3a", "#2f5f2c"), cloth("#efe3c4")
    hand(palm)
    puff([(-.46, -.36), (.46, -.36), (.44, .12), (-.44, .12)], .52, cloth("#c2452e"), smooth=False)
    for z in (-.30, -.18, -.06):
        with at(0, 0, z):
            ring(0, 0, 0, .45, .035, cloth("#c2452e"), squash=(1, .56, 1))
    rng, dots = random.Random(10), rubber("#2f7a3a")
    for i in range(-4, 5):
        for k in range(12):
            x, z = i * .095 + (k % 2) * .047, .28 + k * .095
            if abs(x) < .40:
                ball(x, -.200, z, .024, dots, (1, .7, 1))
    dirt = mat("#3a2414", .95, bump=.8)
    for _ in range(30):
        ball(rng.uniform(-.9, .9), rng.uniform(-.8, -.2), -.36, rng.uniform(.02, .06), dirt)
    return {"turn": 14, "size": 2.3}


def m11():
    t = terracotta()
    rng = random.Random(11)
    lathe([(0, .05), (.42, .05), (.44, 0), (.52, .04), (.72, .92), (.80, .92), (.83, .98), (.83, 1.20), (.78, 1.23)], t, thick=.06)
    lathe([(0, 1.08), (.74, 1.08)], mat("#22150c", .95, bump=1, grain=30))
    crack = [(-1.75, 1.22), (-1.62, 1.04), (-1.78, .86), (-1.55, .66), (-1.66, .46), (-1.44, .28)]
    side = lambda a, z: ((.845 if z > .93 else .53 + (z - .04) * .227) * math.cos(a), (.845 if z > .93 else .53 + (z - .04) * .227) * math.sin(a), z)
    tube([side(a, z) for a, z in crack], [.040, .030, .032, .022, .018, .004], dark(), smooth=False)
    tube([side(a, z) for a, z in [(-1.78, .86), (-1.98, .70), (-1.95, .52)]], [.026, .016, .003], dark(), smooth=False)
    green = mat("#4fa83a", .4, coat=.3, soft=.2)
    for i in range(7):
        a, n = i * TAU / 7 + .3, .40 + .1 * (i % 3)
        def leaf(u, v, a=a, n=n):
            w = .085 * math.sin(math.pi * v) * (1 + .4 * math.sin(v * 22)) + .004
            s_ = (u - .5) * 2 * w
            return n * v * math.cos(a) - s_ * math.sin(a), n * v * math.sin(a) + s_ * math.cos(a), 1.10 + .42 * math.sin(v * 2.2)
        sheet(leaf, green, 6, 24, .012)
    tube([(0, 0, 1.08), (.03, 0, 1.5), (-.03, 0, 1.86), (.02, -.02, 2.12)], [.025, .02, .018], green)
    y = mat("#ffd21e", .5, glow=.12)
    for r, n, z, tilt in ((.23, 18, 2.12, -8), (.17, 14, 2.15, -28), (.10, 10, 2.17, -52)):
        for i in range(n):
            with at(.02, -.02, z, rz=i * 360 / n):
                with at(ry=tilt):
                    ball(r * .62, 0, 0, r * .42, y, (1, .30, .10))
    ball(.02, -.02, 2.18, .06, mat("#f09a12", .7))
    with at(.72, -.86, .03, rx=78, rz=30):
        slab([(-.2, -.16), (.22, -.10), (.12, .2), (-.1, .14)], .07, t, .01)
    return {"turn": 0, "size": 2.25}


def m12():
    g, b = mat("#2f9a4c", .28, coat=.5, wear=.4), brass()
    coil = []
    for i in range(int(3.6 * 30)):
        a = TAU * i / 30
        coil.append((.86 * math.cos(a) + .02 * math.sin(a * 3), .86 * math.sin(a), .10 + .185 * i / 30))
    x, y, z = coil[-1]
    tail = [(-.86, .20, .92), (-.72, -.25, 1.10), (-.46, -.55, 1.45), (-.22, -.62, 1.86), (.0, -.58, 2.02)]
    size = [.098] * 60
    tube(coil + tail, .098, g)
    tube([(0, -.58, 2.02), (.10, -.56, 2.05), (.18, -.55, 2.00)], [.098, .040, .105], g)
    tube([(.18, -.55, 2.0), (.36, -.55, 1.66), (.46, -.62, 1.30)], .098, g)
    for r in (-.036, .036):
        tube([(px * 1.004, py * 1.004, pz + r * 2) for px, py, pz in coil[::2]], .016, mat("#f4d43a", .3)) if r > 0 else None
    with at(.47, -.63, 1.32, rx=8, ry=164):
        lathe([(.11, 0), (.135, .02), (.135, .16), (.10, .19), (.085, .42), (.115, .46), (.115, .56), (.07, .60), (.055, .68)], b)
        for i in range(12):
            a = i * TAU / 12
            cyl(.135 * math.cos(a), .135 * math.sin(a), .03, .016, .12, b, sides=8)
    ball(.62, -.70, .53, .05, mat("#cfeaff", .02, glass=1, ior=1.33), (1, 1, 1.5))
    ball(.66, -.72, .0, .17, mat("#cfeaff", .02, glass=.9, ior=1.33), (1.2, .8, .12))
    return {"turn": -10, "size": 2.15}


def m13():
    red, w = paint("#b8281e", .3), wood("#c08a4e", "#8a5a2c")
    tube([(0, 0, -1.0), (0, 0, .2), (0, 0, 1.18)], [.075, .07, .06], w)
    lathe([(.062, 1.02), (.08, 1.04), (.08, 1.30), (.05, 1.36)], red)
    for k in (-1, 1):
        tube([(0, 0, 1.30), (.22 * k, 0, 1.46), (.46 * k, 0, 1.62)], .035, red)
    box(0, 0, 1.58, 1.86, .10, .11, red, .02)
    for i in range(14):
        x = -.86 + i * 1.72 / 13
        bent = .10 if i == 9 else 0
        tube([(x, 0, 1.66), (x + bent * .3, -.02, 1.92), (x + bent, -.12, 2.14), (x + bent * 1.4, -.26, 2.26)], [.034, .030, .022, .008], steel("#c9cdd2", .2))
    leaf = [mat(c, .6, second="#7a2a10", stretch=(3, 3, 3)) for c in ("#d8702a", "#e0a22e", "#b8401e")]
    rng = random.Random(13)
    for i in range(16):
        x, y, z = rng.uniform(-1.0, 1.0), rng.uniform(-.8, .3), -1.0 + rng.uniform(0, .08)
        if i > 11:
            x, y, z = (-.62, -.2, 1.95) if i == 12 else (.35, -.22, 2.05) if i == 13 else (rng.uniform(-.9, .9), -.5, rng.uniform(.2, 1.0)), -.0, 0
            if isinstance(x, tuple):
                x, y, z = x
        with at(x, y, z, rx=rng.uniform(50, 110), ry=rng.uniform(0, 360), rz=rng.uniform(-40, 40)):
            slab(star(5, .13, .055), .008, leaf[i % 3], .002)
    return {"turn": -24, "size": 2.3}


def m14():
    red, w, k = paint("#c2271d", .25), wood("#c08a4e", "#8a5a2c", "x"), rubber()
    plan = rrect(1.5, 1.15, .22)
    loft(plan, [(.62, .60, .58, .06, 0), (1.16, 1.0, 1.0, 0, 0), (1.20, 1.03, 1.04, 0, 0), (1.18, .97, .96, 0, 0), (.72, .60, .56, .06, 0)], red, .02)
    dirt = mat("#3a2414", .95, bump=1, grain=20)
    ball(.0, 0, 1.02, .62, dirt, (1.05, .80, .42))
    for x, y, c in ((-.2, -.1, "#e85a8a"), (.18, .06, "#f2c832"), (.0, -.28, "#f4f0ea")):
        tube([(x, y, 1.2), (x + .03, y, 1.52)], .016, mat("#3f8a34", .5))
        for i in range(7):
            a = i * TAU / 7
            ball(x + .03 + .075 * math.cos(a), y - .03, 1.55 + .075 * math.sin(a), .045, mat(c, .5), (1, .4, 1))
        ball(x + .03, y - .06, 1.55, .035, mat("#e09a1e", .6))
    for s in (-1, 1):
        tube([(1.10, .09 * s, .32), (.4, .26 * s, .58), (-.5, .40 * s, .72), (-1.45, .46 * s, .86)], .055, w, smooth=False)
        tube([(-1.30, .455 * s, .838), (-1.58, .47 * s, .876)], .072, k, smooth=False)
        tube([(-.40, .40 * s, .70), (-.58, .44 * s, .06), (-.44, .44 * s, .0), (-.24, .40 * s, .66)], .035, steel("#3b3e44"))
        tube([(1.10, .11 * s, .32), (.62, .30 * s, .72)], .03, steel("#3b3e44"))
    ring(1.10, 0, .32, .25, .085, k, rx=90)
    disc(1.10, .32, .20, .07, red)
    cyl(1.10, -.13, .32, .035, .26, steel(), axis="y")
    return {"turn": -24, "size": 2.2}


def m15():
    o, k = mat("#d9681f", .6, wear=.2, bump=.8, grain=60, second="#c25614", stretch=(1, 1, 1)), rubber("#151417")
    def skin(d, out=1.0):
        d = Vector(d).normalized()
        x, y, z = d * out
        z = z * .84
        r = math.hypot(x - .10, y + .15)
        if z > 0:
            z -= .46 * math.exp(-(r / .40) ** 2)
            x, y = x * 1.04, y * 1.04
        else:
            z = max(z, -.62 + .02 * r)
            x, y = x * 1.06, y * 1.06
        return x, y, z + .62
    sheet(lambda u, v: skin((math.sin(math.pi * v) * math.cos(TAU * u), math.sin(math.pi * v) * math.sin(TAU * u), math.cos(math.pi * v))), o, 120, 70, 0)
    n = 90
    for line in ([(math.cos(TAU * i / n), math.sin(TAU * i / n) * .35, math.sin(TAU * i / n) * .94) for i in range(n + 1)],
                 [(0.12, math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n + 1)]):
        tube([skin(p, 1.004) for p in line], .017, k, smooth=False)
    for s in (-1, 1):
        tube([skin((s * (.62 + .30 * math.cos(2 * t)), math.cos(t) * .8, math.sin(t) * .8), 1.004) for t in [TAU * i / n for i in range(n + 1)]], .017, k, smooth=False)
    return {"turn": -18, "size": 2.1}


def m16():
    f = mat("#d2ea3a", .95, bump=1, grain=40, sheen=1, second="#a8c02a", stretch=(1, 1, 1))
    ball(0, 0, 1.0, 1.0, f)
    rng = random.Random(16)
    for _ in range(3800):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if d.y < .35:
            q = (d + Vector((rng.gauss(0, .3), rng.gauss(0, .3), rng.gauss(0, .3)))).normalized()
            a, b = d * .99, d * 1.02 + q * rng.uniform(.02, .055)
            tube([(a.x, a.y, a.z + 1), (b.x, b.y, b.z + 1)], [.006, .002], f, smooth=False)
    seam = []
    for i in range(121):
        t = TAU * i / 120
        p = Vector((.75 * math.cos(t) + .25 * math.cos(3 * t), .75 * math.sin(t) - .25 * math.sin(3 * t), .866 * math.sin(2 * t))).normalized() * 1.035
        seam.append(p)
    with at(0, 0, 1, rx=30, ry=24, rz=10):
        tube(seam, .036, mat("#f3f1e4", .8, bump=.4, grain=40), smooth=False)
    slob = mat("#e6f6ff", .02, glass=1, ior=1.33)
    for x, y, z, r, n in ((-.52, -.80, .58, .05, 1.8), (.30, -.98, .42, .04, 1.5), (.0, -.85, .12, .055, 2.0)):
        ball(x, y, z, r, slob, (1, 1, n))
    ball(-.1, -.75, .0, .42, slob, (1.3, .8, .07))
    return {"turn": 0, "size": 2.05}


def m17():
    r, s, k = paint("#c9281c", .2), chrome(), rubber()
    lathe([(0, .10), (.155, .10), (.155, 1.35), (.175, 1.36), (.175, 1.46), (.12, 1.50), (0, 1.5)], r)
    for h in (.14, 1.36, 1.45):
        ring(0, 0, h, .165, .022, s)
    slab([(-.62, 0), (.62, 0), (.62, .07), (.24, .14), (-.24, .14), (-.62, .07)], .30, k, .025)
    cyl(0, 0, 1.45, .042, .62, s)
    slab([(-.52, 2.02), (.52, 2.02), (.56, 2.10), (.52, 2.20), (.12, 2.22), (.08, 2.02 + .22), (-.08, 2.24), (-.12, 2.22), (-.52, 2.20), (-.56, 2.10)], .15, wood("#a8683a", "#6b3a1c", "x"), .05)
    with at(.0, -.24, .40):
        disc(0, 0, .21, .10, s)
        disc(0, 0, .175, .02, mat("#f8f8f4", .4), y=-.055)
        for i in range(9):
            a = math.radians(225 - i * 33.7)
            slab([(.13 * math.cos(a) - .006, .13 * math.sin(a)), (.13 * math.cos(a) + .006, .13 * math.sin(a)), (.16 * math.cos(a) + .006, .16 * math.sin(a)), (.16 * math.cos(a) - .006, .16 * math.sin(a))], .01, dark(), 0, y=-.068)
        tube([(0, -.07, 0), (-.09, -.07, .08)], .009, mat("#e02a1a", .3))
    tube([(.12, -.1, .24), (.55, -.2, .20), (.78, -.1, .7), (.72, .05, 1.3), (.42, .0, 1.62), (.24, -.05, 1.4), (.22, -.12, 1.0)], .042, k)
    with at(.22, -.13, .98, rx=0, ry=180):
        lathe([(.045, 0), (.075, .02), (.075, .16), (.05, .2)], s)
        box(.09, 0, .02, .035, .05, .20, s, .008)
    return {"turn": -20, "size": 2.3}


def m18():
    f, s, k, t = paint("#0f7f86", .15), chrome(), rubber(), mat("#c98a4a", .6)
    r = .52
    for x in (-.86, .86):
        ring(x, 0, r, r, .036, k, rx=90)
        ring(x, 0, r, r - .035, .016, s, rx=90)
        cyl(x, -.06, r, .045, .12, s, axis="y")
        for i in range(20):
            a = i * TAU / 20
            tube([(x + .03 * math.cos(a + 1), .03 * (-1) ** i, r + .03 * math.sin(a + 1)), (x + (r - .04) * math.cos(a), 0, r + (r - .04) * math.sin(a))], .0045, s, smooth=False)
    seat, crank, head, low = (-.38, 0, 1.24), (-.16, 0, .44), (.56, 0, 1.28), (.60, 0, 1.10)
    for a, b, w in ((crank, seat, .034), (seat, head, .032), (crank, low, .036), (low, (.535, 0, 1.36), .038)):
        tube([a, b], w, f, smooth=False)
    for y in (-.06, .06):
        tube([(-.86, y, r), (seat[0], y * .4, 1.18)], .018, f, smooth=False)
        tube([(-.86, y, r), (crank[0], y * .6, .44)], .020, f, smooth=False)
        tube([low, (.68, y, .86), (.86, y, r)], [.03, .024, .018], f)
    tube([seat, (-.42, 0, 1.44)], .022, s, smooth=False)
    puff([(-.72, 1.47), (-.62, 1.56), (-.40, 1.53), (-.12, 1.49), (-.12, 1.45), (-.40, 1.43), (-.60, 1.42)], .20, leather("#4a2a16"))
    tube([(.535, 0, 1.36), (.53, 0, 1.46), (.70, 0, 1.49)], .024, s)
    for y in (-1, 1):
        tube([(.70, 0, 1.49), (.70, .16 * y, 1.49), (.76, .20 * y, 1.49), (.90, .20 * y, 1.44), (.92, .20 * y, 1.28), (.76, .20 * y, 1.20), (.66, .20 * y, 1.21)], .026, t)
        tube([(crank[0], .10 * y, .44), (crank[0] + .17 * y, .11 * y, .44 - .10 * y)], .016, s, smooth=False)
        box(crank[0] + .17 * y, .17 * y, .425 - .10 * y, .13, .09, .03, k, .008)
    ring(crank[0], -.08, .44, .135, .012, s, rx=90)
    ring(crank[0], -.08, .44, .09, .010, s, rx=90)
    ring(-.86, -.08, r, .075, .018, s, rx=90)
    tube([(-.16, -.08, .575), (-.86, -.08, r + .08)], .008, dark(), smooth=False)
    tube([(-.16, -.08, .305), (-.86, -.08, r - .08)], .008, dark(), smooth=False)
    return {"turn": -22, "size": 2.25}


def m19():
    b, w, k = plastic("#c8281e", .3), plastic("#f0efe9", .35), rubber()
    box(0, 0, .16, 1.72, 1.02, .92, b, .10, taper=1.05)
    box(0, 0, 1.06, 1.88, 1.14, .10, w, .04)
    box(0, 0, 1.13, 1.84, 1.10, .20, w, .09)
    box(-.35, 0, 1.30, .58, .74, .035, w, .015)
    for x in (.35, .72):
        ring(x, -.18, 1.335, .11, .02, w)
        ring(x, .22, 1.335, .11, .02, w)
    slab(rrect(.30, .26, .04, 0, 1.02), .05, w, .015, y=-.60)
    slab(rrect(1.0, .42, .06, 0, .58), .03, mat("#f0efe9", .4), .01, y=-.54)
    words("LAKE  DAY", .30, b, 0, -.555, .58, .012, "BigShouldersDisplay-ExtraBold", wide=.86)
    for y in (-.46, .46):
        ring(.72, y, .19, .13, .06, k, rx=90)
        disc(.72, .19, .11, .08, w, y=y)
    box(-.72, 0, .0, .14, .80, .18, k, .03)
    tube([(-.94, -.36, .92), (-1.22, -.36, 1.40), (-1.26, -.30, 1.48), (-1.26, .30, 1.48), (-1.22, .36, 1.40), (-.94, .36, .92)], .038, steel())
    tube([(-1.27, -.2, 1.485), (-1.27, .2, 1.485)], .055, k, smooth=False)
    ice = mat("#e8f8ff", .05, glass=.9, ior=1.31)
    cyl(.90, -.30, .30, .05, .10, w, axis="x")
    ball(1.02, -.30, .10, .035, ice, (1, 1, 1.5))
    ball(1.0, -.32, .0, .13, ice, (1.1, .8, .1))
    return {"turn": -26, "size": 2.15}


def m20():
    n = mat("#f2f4f6", .28, soft=.25, coat=.4)
    def strap(u, v):
        a = -math.pi * .5 + u * TAU * .985
        r = .74 + .05 * math.cos(a * 2)
        return r * math.cos(a), (v - .5) * .30, .98 + r * math.sin(a) * 1.08
    sheet(strap, n, 140, 4, .05)
    for i in range(64):
        u = .08 + i * .010
        sheet(strap, n, 1, 2, .02, u=(u, u + .0045), v=(.16, .84), lift=-.032)
    with at(.02, 0, .18):
        box(0, 0, -.20, .44, .46, .30, n, .05)
        box(-.02, 0, -.215, .18, .34, .33, dark(), .01)
        box(.06, 0, -.10, .08, .30, .24, n, .01)
    tube_ = lambda u, v: (-.06 - .92 * u, (v - .5) * (.30 - .16 * max(0, u - .8) * 5), .10 - .13 * math.sin(u * 2.6) + .32 * u * u)
    sheet(tube_, n, 40, 4, .05)
    return {"turn": -34, "size": 2.1, "float": .06}


def screw(x, y, z, s, rx, ry, rz, metal, slot=True):
    with at(x, y, z, rx, ry, rz, s):
        lathe([(0, 0), (.03, .05), (.045, .16), (.05, .8), (.13, .90), (.13, .93), (0, .96)], metal, sides=16)
        for i in range(8):
            ring(0, 0, .18 + i * .07, .052, .012, metal)
        box(0, 0, .945, .20, .03, .02, dark(), 0)


def m21():
    g, metals = glass("#eef8f6"), [brass(), steel(), mat("#8f8a80", .4, 1), copper(), steel("#e0dccf", .2)]
    lathe([(0, .02), (.60, .02), (.68, .06), (.72, .16), (.72, 1.30), (.66, 1.46), (.58, 1.54), (.58, 1.60)], g, thick=.035)
    lathe([(0, 1.80), (.60, 1.80), (.64, 1.77), (.645, 1.56), (.60, 1.55)], paint("#c8a24a", .3), thick=.03)
    for i in range(3):
        ring(0, 0, 1.60 + i * .06, .648, .010, paint("#c8a24a", .3))
    rng = random.Random(21)
    for i in range(120):
        r, a = .50 * rng.random() ** .5, rng.random() * TAU
        screw(r * math.cos(a), r * math.sin(a), .14 + rng.random() * .92, rng.uniform(.30, .44), rng.uniform(40, 140), rng.uniform(-60, 60), rng.uniform(0, 360), metals[i % 5])
    screw(-.86, -.55, .07, .62, 88, 0, 62, metals[0])
    screw(.80, -.72, .07, .55, 90, 0, -40, metals[1])
    screw(.98, -.30, .06, .48, 90, 0, 20, metals[3])
    sheet(lambda u, v: (.762 * math.sin((u - .5) * 1.5), -.762 * math.cos((u - .5) * 1.5), .52 + .42 * v), mat("#f2e8ce", .8), 20, 2, .008)
    words("MISC.", .28, mat("#2a2420", .8), 0, -.78, .73, .006, "Kalam-Regular")
    return {"turn": -6, "size": 2.15}


def m22():
    g = mat("#164a2a", .5, wear=.3)
    rng = random.Random(22)
    path = []
    for i in range(38):
        a = i * TAU / 6.6
        r = .55 + .30 * math.sin(i * 1.9) + rng.uniform(-.1, .1)
        path.append((r * math.cos(a) * 1.2, r * math.sin(a) * .75, .20 + .70 * (.5 + .5 * math.sin(i * 2.7)) + .012 * i))
    path += [(.35, -.45, 1.55), (.0, -.5, 1.92), (-.45, -.42, 1.86), (-.82, -.42, 1.40)]
    tube(path, .024, g)
    tube([(x + .03, y + .02, z + .02) for x, y, z in path], .022, g)
    codes = ("#ff3a2a", "#ffc02a", "#38d86a", "#3a8cff", "#ff5ad0")
    track = path
    for i in range(1, len(track) - 1):
        x, y, z = track[i]
        out = Vector((x, y - .2, (z - .8) * .8)).normalized()
        dead = i == 38
        tilt = out.to_track_quat("Z", "Y").to_euler()
        with at(x, y, z, math.degrees(tilt.x), math.degrees(tilt.y), math.degrees(tilt.z), 1.25):
            cyl(0, 0, 0, .038, .09, g, sides=16)
            color = mat("#8a8f94", .15, coat=1) if dead else mat(codes[i % 5], .12, glow=1.5, coat=1)
            lathe([(.035, .08), (.058, .13), (.064, .19), (.045, .27), (.012, .33), (0, .335)], color, sides=20, smooth=True)
    return {"turn": -10, "size": 2.15}


def m23():
    y, s = paint("#f0a91c", .3), steel()
    for front in (True, False):
        with at(0, -.55 if front else .55, 0, rx=-13 if front else 13):
            for k in (-1, 1):
                with at(.46 * k, 0, 0, ry=-4.5 * k):
                    box(0, 0, 0, .09, .16, 2.28, y, .015)
                    box(0, 0, -.02, .13, .22, .07, rubber(), .02)
            for i in range(6 if front else 3):
                z = .30 + i * (.34 if front else .68)
                w = .88 - z * .155
                if front:
                    box(0, 0, z, w, .24, .05, steel("#d5dadf", .25), .01)
                else:
                    box(0, 0, z, w, .06, .05, y, .01)
    box(0, 0, 2.20, .66, .42, .10, plastic("#d8361e"), .03)
    for k in (-1, 1):
        tube([(.42 * k, -.36, .95), (.41 * k, .0, .90), (.42 * k, .36, .95)], .018, s, smooth=False)
    return {"turn": -28, "size": 2.3}


def m24():
    r, s = paint("#c4201a", .16), chrome()
    box(0, 0, 0, 1.9, .92, .78, r, .035)
    with at(rz=90):
        slab([(-.46, .79), (.46, .79), (.46, .93), (.24, 1.18), (-.24, 1.18), (-.46, .93)], 1.9, r, .025)
    box(0, 0, .765, 1.94, .96, .035, s, .008)
    for x in (-.55, .55):
        box(x, -.48, .62, .20, .05, .30, s, .015)
        box(x, -.51, .72, .11, .05, .14, s, .012)
    for x in (-.93, .93):
        for y in (-.44, .44):
            box(x, y, .0, .10, .10, .12, s, .02)
    tube([(-.42, 0, 1.18), (-.42, 0, 1.36), (-.34, 0, 1.42), (.34, 0, 1.42), (.42, 0, 1.36), (.42, 0, 1.18)], .04, s)
    tube([(-.27, 0, 1.42), (.27, 0, 1.42)], .068, rubber(), smooth=False)
    slab(rrect(.72, .26, .05, 0, .36), .02, s, .008, y=-.47)
    words("FORTY POUNDS", .15, r, 0, -.485, .36, .008, "BigShouldersDisplay-ExtraBold", wide=.62)
    with at(-.98, -.78, .05, rz=20):
        with at(rx=-90):
            slab([(-.05, -.5), (.05, -.5), (.05, .34), (.15, .44), (.15, .62), (.06, .66), (.06, .52), (-.06, .52), (-.06, .66), (-.15, .62), (-.15, .44), (-.05, .34)], .06, s, .015)
    return {"turn": -26, "size": 2.15}


def m25():
    r, g, k, s = paint("#b81c16", .14), gold(), rubber("#141416"), chrome()
    plan = [(.86, 0), (.80, .40), (.52, .64), (0, .68), (-.52, .64), (-.80, .52), (-.80, -.52), (-.52, -.64), (0, -.68), (.52, -.64), (.80, -.40)]
    loft(plan, [(.20, 1.02, 1.02), (.46, 1.0, 1.0), (.56, .92, .92), (.60, .78, .78)], r, .04, 2)
    for x, y, w in ((.62, -.70, .20), (.62, .70, .20), (-.70, -.70, .27), (-.70, .70, .27)):
        ring(x, y, w, w - .05, .062, k, rx=90)
        disc(x, w, w * .60, .10, g, y=y)
        ring(x, y - .055, w, w * .30, .02, s, rx=90)
    lathe([(0, .58), (.40, .58), (.42, .62), (.42, .84), (.38, .92), (.34, 1.02), (.12, 1.06), (0, 1.06)], k)
    for i in range(5):
        ring(0, 0, .66 + i * .05, .425, .012, s)
    ring(0, 0, .98, .36, .025, g)
    box(.40, 0, .66, .26, .30, .26, s, .05)
    cyl(.52, .0, .86, .07, .14, g)
    cyl(.40, -.20, .74, .085, .16, s, axis="-y")
    for y in (-.46, .46):
        tube([(-.62, y, .50), (-1.05, y, 1.05), (-1.42, y * .95, 1.62), (-1.52, y * .85, 1.74)], .034, g)
    tube([(-1.52, -.40, 1.74), (-1.55, 0, 1.77), (-1.52, .40, 1.74)], .050, k)
    tube([(-1.22, -.45, 1.30), (-1.22, .45, 1.30)], .024, g, smooth=False)
    tube([(-.05, -.12, 1.05), (-.10, -.46, 1.50), (-.06, -.72, 1.98)], .013, mat("#f4ead0", .6))
    with at(-.06, -.74, 2.02, rx=-34, ry=90):
        lathe([(0, -.20), (.06, -.19), (.075, 0), (.06, .19), (0, .20)], g, smooth=True)
    words("1ST PULL", .24, g, -.02, -.675, .36, .012, "BigShouldersDisplay-ExtraBold", wide=.6)
    puffs = mat("#fff2d8", .9, soft=.5, glow=.2)
    return {"turn": -30, "size": 2.25}
