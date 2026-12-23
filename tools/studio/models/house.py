from kit import *


def m00():
    w, d = wood("#c08a50", "#8a5a30"), mat("#0d0807", .85, bump=.6, grain=22)
    tube([(0, 0, 0), (0, .02, .7), (0, 0, 1.5), (0, 0, 2.15)], [.10, .085, .07, .09], w)
    puff([(-.1, 2.02), (-.36, 2.3), (-.43, 2.7), (-.30, 3.08), (0, 3.22), (.30, 3.08), (.43, 2.7), (.36, 2.3), (.1, 2.05)], .2, w)
    puff([(0, 2.25), (-.25, 2.4), (-.32, 2.7), (-.2, 3.0), (0, 3.08), (.2, 3.0), (.32, 2.7), (.25, 2.4)], .05, wood("#8f5f34", "#5e3a1c"), y=-.095)
    puff([(.18, 2.28), (.12, 2.5), (.22, 2.62), (.15, 2.85), (.27, 3.13), (.41, 2.9), (.46, 2.66), (.40, 2.32)], .24, d)
    return {"lean": 24, "turn": -16, "size": 2.3}


def m01():
    s = steel("#d5dade", .14)
    with at(rx=38):
        lathe([(0, .46), (.3, .44), (.66, .33), (.95, .13), (1.04, .03), (1.12, .02), (1.14, .0), (1.12, -.02), (1.03, -.02)], s, thick=.03, smooth=False)
        for r, h in ((.72, .30), (.9, .175)):
            ring(0, 0, h, r, .008, steel("#8b949c"))
        lathe([(0, .46), (.16, .46), (.13, .52), (.10, .60), (.24, .68), (.27, .76), (.2, .83), (0, .85)], plastic("#121215", .2), smooth=True)
        ring(0, 0, .47, .17, .02, s)
        cyl(.45, -.38, .30, .035, .03, dark())
    return {"turn": -12, "float": .30, "size": 2.05}


def m02():
    rng = random.Random(2)
    glaze, band = ceramic("#f3eddd"), ceramic("#1f5fa8")
    lathe([(0, .06), (.42, .06), (.44, 0), (.50, 0), (.50, .09), (.82, .32), (1.04, .70), (1.12, 1.02)], glaze, thick=.05)
    for h, r, t in ((.92, 1.118, .035), (.80, 1.09, .014), (.72, 1.066, .014)):
        ring(0, 0, h, r, t, band)
    pop, butter = mat("#fff4d6", .7, soft=.3, bump=.3, grain=9), mat("#f6c95c", .5, soft=.3, bump=.3, grain=9)
    for _ in range(130):
        r, a = .98 * rng.random() ** .5, rng.random() * TAU
        x, y, z = r * math.cos(a), r * math.sin(a), .98 + (1 - r * r) * .42 + rng.uniform(-.05, .05)
        for _ in range(4):
            ball(x + rng.uniform(-.06, .06), y + rng.uniform(-.06, .06), z + rng.uniform(-.05, .05), rng.uniform(.05, .085), pop if rng.random() < .8 else butter)
    for x, y, z in ((-.9, -.75, .07), (.75, -.95, .07)):
        for k in range(4):
            ball(x + rng.uniform(-.05, .05), y + rng.uniform(-.05, .05), z + rng.uniform(-.02, .04), .065, pop)
    return {"size": 2.15}


def m03():
    w, face, inside = wood("#a86c3e", "#7a4726", "x"), mat("#d8e2dc", .4, coat=.3, wear=.6), wood("#c79a66", "#a5774a", "x")
    box(0, -.80, 0, 2.1, .12, .72, face, .03)
    box(0, -.87, .10, 1.84, .03, .52, face, .02)
    for k in (-1, 1):
        box(.93 * k, 0, .06, .07, 1.5, .54, inside)
    box(0, .74, .06, 1.9, .07, .5, inside)
    box(0, 0, .06, 1.86, 1.5, .04, inside)
    cyl(0, -.86, .36, .05, .12, brass(), axis="-y")
    ball(0, -1.03, .36, .11, brass(), (1, .7, 1))
    s = steel()
    for i, (x, tilt) in enumerate(((-.62, -9), (-.38, 6), (-.12, -4), (.16, 12), (.45, -8), (.68, 9))):
        with at(x, .1, .3, rx=-14, ry=tilt):
            if i % 3 == 0:
                tube([(0, 0, 0), (0, 0, .9)], [.045, .05], w)
                puff(circle(.17, 0, 1.08, 20, 1, 1.25), .10, w)
            elif i % 3 == 1:
                tube([(0, 0, 0), (0, 0, .85)], [.03, .035], s)
                for k in range(4):
                    a = k * math.pi / 4
                    tube([(0, 0, .8), (.17 * math.cos(a), .17 * math.sin(a), 1.05), (0, 0, 1.38), (-.17 * math.cos(a), -.17 * math.sin(a), 1.05), (0, 0, .8)], .010, s)
            else:
                tube([(0, 0, 0), (0, 0, .8)], [.05, .04], plastic("#c2362c"))
                slab([(-.13, .8), (.13, .8), (.15, 1.25), (-.15, 1.25)], .03, s, holes=[rrect(.03, .28, .012, x_, 1.04) for x_ in (-.07, 0, .07)])
    return {"turn": -24, "lean": 4, "size": 2.1}


def m04():
    glaze, lower = ceramic("#f5efe2"), ceramic("#0f6e78")
    lathe([(0, .05), (.56, .05), (.60, 0), (.66, .03), (.70, .12), (.70, 1.45), (.72, 1.5)], glaze, thick=.07)
    lathe([(.60, -.02), (.68, .01), (.742, .10), (.742, .66)], lower, thick=.012)
    def drip(u, v):
        a = u * TAU
        low = .66 + .10 * math.sin(a * 5) + .09 * math.sin(a * 8 + 1) + .05 * math.sin(a * 13 + 2)
        return .744 * math.cos(a), .744 * math.sin(a), .30 + (low - .30) * v
    sheet(drip, lower, 160, 8, .018)
    tube([(.66, 0, 1.22), (.98, 0, 1.24), (1.16, 0, .95), (1.08, 0, .55), (.68, 0, .34)], [.085, .08, .085, .08, .085], glaze)
    lathe([(0, 1.28), (.66, 1.28)], liquid("#3a1a0c"))
    return {"turn": -28, "size": 2.0}


def m05():
    clear, core = mat("#ffd98a", .08, glass=.75, coat=1, second="#f2b850", stretch=(1, 1, 9)), mat("#b98a5a", .85, bump=.3, grain=40)
    with at(0, 0, 1.05, rx=90):
        lathe([(.72, -.30), (.98, -.30), (.98, .30), (.72, .30), (.72, -.30)], clear)
        lathe([(.64, -.31), (.72, -.31), (.72, .31), (.64, .31), (.64, -.31)], core)
        for r in (.78, .84, .9, .95):
            ring(0, 0, .302, r, .004, mat("#b87a24", .3))
    sheet(lambda u, v: (.70 + u * .62 - .1 * u * u, -.3 + .6 * v, 1.74 + .10 * u - .55 * u ** 2.4 + .02 * math.sin(v * 9 + u * 5) * u), clear, thick=.012)
    return {"turn": -32, "size": 2.05}


def m06():
    with at(rz=0):
        cyl(0, 0, 0, .52, 1.55, mat("#141416", .25, .2, coat=1), bevel=.03)
        cyl(0, 0, 1.55, .521, .62, copper(), bevel=.03)
        cyl(0, 0, 2.17, .46, .03, steel())
        cyl(0, 0, 2.2, .17, .13, steel(), bevel=.03)
        ring(0, 0, 1.55, .521, .008, brass())
        words("DEAD?", .36, gold(), y=-.525, z=.92, depth=.012, wide=.72)
        words("1.5 V", .15, gold(), y=-.525, z=.62, depth=.01)
        words("+", .4, dark(), y=-.525, z=1.86, depth=.01)
    crust = mat("#7fd8c0", .9, bump=1, grain=30)
    rng = random.Random(6)
    for _ in range(70):
        a, r = rng.uniform(-2.4, .2), rng.uniform(.38, .53)
        ball(r * math.cos(a), r * math.sin(a), 2.17 + rng.uniform(-.24, .05) * (r > .48), rng.uniform(.02, .06), crust)
    return {"turn": 8, "lean": 9, "size": 2.25}


def m07():
    b = mat("#c9963e", .3, 1, wear=.5, bump=.2, grain=14, second="#7a5a2c", stretch=(3, 3, 3))
    for x, z in ((0, 2.42), (-.27, 2.02), (.27, 2.02)):
        ring(x, 0, z, .23, .062, b, rx=90)
    ball(0, 0, 2.14, .12, b, (1, .7, 1))
    lathe([(.07, 0), (.085, .02), (.085, 1.45), (.13, 1.49), (.13, 1.56), (.09, 1.6), (.09, 1.68), (.15, 1.73), (.15, 1.80), (.08, 1.86)], b)
    slab([(.05, .10), (.50, .10), (.50, .26), (.38, .26), (.38, .34), (.50, .34), (.50, .62), (.36, .62), (.36, .52), (.24, .52), (.24, .62), (.05, .62)], .09, b, .012)
    cyl(0, 0, -.06, .06, .08, b)
    return {"lean": 16, "turn": -24, "float": .18, "size": 2.3}


def m08():
    red, cream, g = mat("#a81e22", .3, coat=.6), mat("#f4e6c8", .55), gold()
    with at(0, .1, 0, rx=-6):
        with at(-.52, 0, 0, rz=-24):
            box(-.02, 0, 0, 1.0, .02, 2.15, red, .004)
            ring(0, -.014, 1.42, .32, .012, g, rx=90)
            slab(star(8, .26, .13, 0, 1.42), .012, g, .003, y=-.018)
            words("GOLDEN", .27, g, y=-.018, z=.84, wide=.82)
            words("DUMPLING", .27, g, y=-.018, z=.62, wide=.82)
            words("SINCE FOREVER", .10, g, y=-.018, z=.40, wide=.7)
        with at(.44, -.02, 0, rz=22):
            box(0, 0, 0, 1.0, .02, 2.15, cream, .004)
            words("NO. 1  DUMPLINGS", .125, red, y=-.014, z=1.88, wide=.84, depth=.004)
            for i in range(11):
                w = (.62, .5, .7, .56)[i % 4]
                box(-.42 + w / 2 * .9, -.012, 1.66 - i * .135, w * .9, .004, .038, mat("#5a4a3a", .8), 0)
                box(.36, -.012, 1.66 - i * .135, .11, .004, .038, red, 0)
    dough = mat("#f6e4c4", .5, soft=.5, bump=.1)
    for x, y, t in ((-.42, -.72, 10), (.12, -.84, -25), (.62, -.66, 40)):
        with at(x, y, .0, rz=t):
            ball(0, 0, .12, .25, dough, (1.1, .72, .62))
            for i in range(7):
                a = -.9 + i * .3
                ball(.24 * math.sin(a), 0, .16 + .12 * math.cos(a), .055, dough, (.8, 1.2, 1))
    return {"turn": 0, "size": 2.15}


def m09():
    s, h = steel("#dde3e9", .12), plastic("#141418", .18)
    for k in (-1, 1):
        with at(0, .035 * k, 1.55, ry=16 * k):
            slab([(-.13 * k, -.3), (.13 * k, -.24), (.15 * k, .1), (.115 * k, .9), (.0, 1.78), (-.03 * k, 1.78), (-.085 * k, .5)], .055, s, .018)
            tube([(0, 0, -.12), (.03 * k, 0, -.36), (.10 * k, 0, -.58)], [.13, .105, .09], h)
            with at(.24 * k, 0, -.98, ry=-12 * k):
                ring(0, 0, 0, .40, .095, h, rx=90, squash=(.80, 1.12, 1.1))
    cyl(0, -.13, 1.55, .10, .26, brass(), axis="y")
    box(0, -.14, 1.535, .14, .02, .03, dark(), .002)
    return {"turn": -20, "lean": 0, "size": 2.3, "float": .06}


def sock(body, stripe, tip, bend=1):
    path = [(0, 0, 2.3), (0, 0, 1.7), (-.02, 0, 1.1), (.0, 0, .62), (.22, 0, .36), (.62, 0, .32), (1.02, 0, .30)]
    path = [(x * bend, y, z) for x, y, z in path]
    size = [.40, .37, .345, .375, .37, .325, .29]
    tube(path, size, body)
    ball(1.04 * bend, 0, .30, .29, tip)
    tube(path, [s + .012 for s in size], tip, part=(.90, 1))
    for a in (.10, .19, .28):
        tube(path, [s + .008 for s in size], stripe, part=(a, a + .045))
    for i in range(22):
        t = i * TAU / 22
        tube([(.40 * math.cos(t), .40 * math.sin(t), 2.08), (.41 * math.cos(t), .41 * math.sin(t), 2.36)], .042, body)
    ball(.02 * bend, 0, .44, .35, tip, (.95, 1.03, 1.0))
    lathe([(0, 2.30), (.39, 2.30)], dark())


def m10():
    sock(knit("#e9e4d8"), knit("#d2402e"), knit("#2b4c7e"))
    return {"turn": -10, "lean": -8, "size": 2.2, "float": .10}


def m11():
    w = wood("#dcae72", "#b98448")
    for k in (-1, 1):
        with at(.0, 0, 1.18, ry=5.5 * k):
            slab([(.09 * k, -1.2), (.30 * k, -1.16), (.27 * k, .15), (.25 * k, 1.05), (.15 * k, 1.18), (.045 * k, 1.12), (.03 * k, .9), (.10 * k, .72), (.04 * k, .5), (.05 * k, .2), (.10 * k, .04)], .40, w, .025)
    s = steel()
    for i in range(6):
        ring(0, -.24 + i * .095, 1.20, .135, .035, s, rx=90)
    tube([(.13, -.25, 1.2), (.36, -.24, 1.28), (.36, .24, 1.28), (.13, .25, 1.2)], .032, s)
    tube([(-.13, -.25, 1.2), (-.36, -.24, 1.28), (-.36, .24, 1.28), (-.13, .25, 1.2)], .032, s)
    return {"turn": -30, "lean": 6, "size": 2.3}


def m12():
    skin, white, red = mat("#dff2ff", .10, glass=.92), plastic("#f1f1ee", .3), plastic("#d63a2a", .25)
    lathe([(0, 0), (.50, 0), (.56, .05), (.57, .2), (.55, 1.0), (.46, 1.28), (.22, 1.46), (.19, 1.52), (.19, 1.66)], skin, thick=.02)
    lathe([(0, .03), (.50, .03), (.535, .10), (.53, .82), (0, .82)], liquid("#3aa6e8"))
    tube([(0, 0, 1.5), (.02, 0, .8), (.10, 0, .08)], .025, white)
    cyl(0, 0, 1.60, .235, .20, red)
    for i in range(20):
        a = i * TAU / 20
        cyl(.235 * math.cos(a), .235 * math.sin(a), 1.61, .014, .18, red, sides=10)
    slab([(-.52, 2.02), (-.52, 2.20), (-.42, 2.26), (.30, 2.30), (.46, 2.20), (.40, 1.98), (.16, 1.80), (-.12, 1.80), (-.16, 1.96)], .26, white, .05)
    cyl(-.52, 0, 2.11, .10, .13, red, axis="-x", bevel=.02)
    slab([(-.20, 1.96), (-.30, 1.94), (-.40, 1.72), (-.38, 1.45), (-.31, 1.44), (-.30, 1.66), (-.14, 1.82)], .13, red, .03)
    label = mat("#f6f3ea", .6)
    sheet(lambda u, v: (.578 * math.sin((u - .5) * 1.9), -.578 * math.cos((u - .5) * 1.9), .28 + .62 * v), label, thick=.008)
    words("?", .62, mat("#1b4f8a", .4), y=-.60, z=.59, depth=.01)
    return {"turn": 14, "size": 2.25}


def m13():
    c, body, k = chrome(), paint("#1c7c86", .2), plastic("#121214", .25)
    plan = [(1.22, 0), (1.02, .20), (.70, .36), (.30, .46), (-.4, .50), (-.86, .48), (-.92, .40), (-.92, -.40), (-.86, -.48), (-.4, -.50), (.30, -.46), (.70, -.36), (1.02, -.20)]
    loft(plan, [(0, 1, 1), (.10, 1, 1)], c, .02)
    loft(plan, [(.10, .95, .93, -.01, 0), (.30, .92, .88, -.02, 0), (.48, .80, .74, -.06, 0), (.60, .60, .52, -.12, 0)], body, .06, 2)
    tube([(.55, 0, .52), (.52, 0, .92), (.30, 0, 1.14), (-.2, 0, 1.17), (-.62, 0, 1.13), (-.80, 0, .86), (-.74, 0, .50)], [.12, .12, .13, .13, .135, .12, .13], k)
    cyl(.02, 0, .60, .24, .06, c)
    cyl(.02, 0, .65, .20, .07, k)
    box(.1, 0, .72, .16, .04, .02, plastic("#ff5a30"))
    tube([(-.80, 0, 1.0), (-1.05, .05, 1.25), (-1.12, .3, 1.0), (-1.05, .5, .35), (-.6, .72, .05), (.3, .78, .05), (.9, .7, .05)], .045, cloth("#c7b38c", "#3a3026"))
    ball(.93, 0, .33, .045, plastic("#ff3a2a", .2))
    return {"turn": -22, "size": 2.15}


def bucket(z, band, grip, inside, handle):
    lathe([(.0, .04), (.62, .04), (.66, .0), (.70, .05), (1.0, 1.5), (1.05, 1.53), (1.07, 1.5)], z, thick=.022)
    for h, r in ((.42, .775), (1.18, .932)):
        ring(0, 0, h, r + .012, .02, band)
    ring(0, 0, 1.53, 1.045, .035, band)
    lathe([(0, 1.22), (.93, 1.22)], inside)
    for k in (-1, 1):
        with at(1.03 * k, 0, 1.32, rz=90):
            slab(circle(.17, 0, 0, 24, 1, 1.15), .05, band, .012)
        cyl(1.0 * k, 0, 1.36, .055, .13, handle, axis="x" if k > 0 else "-x")
    tube([(1.08 * math.cos(t), .30 * math.sin(t), 1.36 + 1.02 * math.sin(t)) for t in [i * math.pi / 16 for i in range(17)]], .024, handle)
    with at(0, .30, 2.38, ry=90):
        lathe([(.03, -.26), (.085, -.24), (.075, 0), (.085, .24), (.03, .26)], grip, smooth=True)


def m14():
    bucket(zinc(), zinc(), wood("#8d2f22", "#5a1c14"), liquid("#3a7f9c"), steel())
    return {"turn": -16, "size": 2.25}


def m15():
    k, soft = plastic("#17181c", .28), rubber("#2c2d33")
    with at(0, 0, 1.2):
        slab(rrect(.78, 2.3, .17), .26, k, .05)
        slab(rrect(.66, 2.16, .12), .02, mat("#0c0c0f", .15, coat=1), .006, y=-.135)
        disc(-.20, .93, .072, .05, plastic("#e23b2e", .25), y=-.155, bevel=.015)
        for r in range(4):
            for c in range(3):
                disc(-.20 + c * .20, .66 - r * .175, .066, .045, soft, y=-.155, bevel=.015)
        ring(0, -.15, -.26, .20, .036, soft, rx=90)
        disc(0, -.26, .10, .05, plastic("#cfd3d8"), y=-.155, bevel=.015)
        for i, code in enumerate(("#d8362c", "#3aa455", "#e8bd3a", "#3a78d8")):
            slab(rrect(.11, .055, .02, -.225 + i * .15, -.60), .04, plastic(code, .25), .008, y=-.155)
        for c in (-1, 1):
            slab(rrect(.12, .24, .05, .18 * c, -.86), .045, soft, .012, y=-.155)
    for x, y, z, ry, rz in ((.78, -.5, .42, 34, 0), (-.80, -.42, .55, -24, 0)):
        with at(x, y, z, ry=ry):
            cyl(0, 0, -.33, .115, .46, mat("#1b1b1e", .25, coat=1))
            cyl(0, 0, .13, .1155, .20, copper())
            cyl(0, 0, .33, .04, .04, steel())
    return {"turn": -16, "lean": 6, "size": 2.3, "float": .10}


def m16():
    c, shine = mat("#d98850", .24, 1, wear=.4, bump=.06, grain=8), mat("#f0a468", .14, 1, wear=.3)
    with at(0, 0, 1.05):
        disc(0, 0, 1.05, .15, c)
        with at(rx=90):
            lathe([(.94, .06), (1.05, .06), (1.06, .11), (.96, .11), (.94, .06)], shine)
        for i in range(90):
            a = i * TAU / 90
            ball(.90 * math.cos(a), -.077, .90 * math.sin(a), .014, shine)
        words("1", 1.25, shine, -.20, -.075, .0, .06, "BigShouldersDisplay-ExtraBold")
        words("\u00a2", .95, shine, .28, -.075, .0, .06, "Barlow-SemiBold")
        for x, z, k in ((0, .66, 1), (-.28, .58, .7), (.28, .58, .7)):
            slab(star(5, .12 * k, .05 * k, x, z), .06, shine, .01, y=-.08)
        words("ONE  CENT", .22, shine, 0, -.075, -.62, .05, "BigShouldersDisplay-ExtraBold")
    lint = cloth("#7d8fa8")
    rng = random.Random(16)
    for _ in range(9):
        x = rng.uniform(-.9, .9)
        tube([(x, rng.uniform(-.7, -.3), .03), (x + .1, rng.uniform(-.7, -.3), .09), (x + .2, rng.uniform(-.7, -.3), .03)], .008, lint)
    return {"turn": -20, "size": 2.1}


def m17():
    base, b = ceramic("#1d5c55"), brass()
    lathe([(0, .06), (.42, .06), (.44, 0), (.46, .06), (.36, .12), (.20, .17), (.16, .24), (.34, .42), (.44, .64), (.36, .90), (.17, 1.08), (.12, 1.16)], base, smooth=False)
    ring(0, 0, .06, .44, .035, b)
    ring(0, 0, 1.15, .125, .03, b)
    cyl(0, 0, 1.15, .035, .55, b)
    ball(0, 0, 1.55, .16, neon("#ffd48a", 26), (1, 1, 1.2))
    lathe([(.78, 1.12), (.50, 2.05)], mat("#ffdf9e", .8, glow=1.15, second="#ffb95c", stretch=(.6, .6, 3)), thick=.012)
    for r, h in ((.785, 1.12), (.503, 2.05)):
        ring(0, 0, h, r, .02, mat("#7a2a1c", .6))
    for i in range(14):
        ball(.30, -.30, 1.32 - i * .045, .016, b)
    ball(.30, -.30, .66, .045, b, (1, 1, 1.4))
    cyl(0, 0, 2.02, .02, .14, b)
    ball(0, 0, 2.19, .055, b)
    return {"turn": 0, "size": 2.25}


def m18():
    v, legs = mat("#a03a26", .75, wear=.2, bump=.35, grain=46, sheen=.9, second="#7f2a1a", stretch=(1.2, 1.2, 1.2)), wood("#5a3219", "#2f180b")
    box(0, 0, .22, 1.35, 1.15, .42, v, .10)
    box(0, -.10, .60, 1.08, 1.05, .26, v, .12)
    with at(0, .46, .50, rx=-10):
        box(0, 0, 0, 1.42, .36, 1.30, v, .16)
        box(0, -.16, .18, 1.02, .30, .98, v, .14)
        for x in (-.28, 0, .28):
            for z in (.55, .88):
                ball(x, -.318, z, .032, v)
    for k in (-1, 1):
        box(.76 * k, -.06, .22, .32, 1.22, .62, v, .10)
        cyl(.76 * k, -.70, .86, .20, 1.24, v, axis="y", bevel=.06)
        for y in (-.5, .5):
            cyl(.62 * k, y, 0, .05, .26, legs, top=.075)
    with at(.30, -.10, .90, rx=-30, ry=18, rz=8):
        puff(rrect(.62, .62, .10), .26, cloth("#e0b04a", "#c8903a"), smooth=False)
    return {"turn": -26, "size": 2.1}


def m19():
    side = [(-.75, .75), (-.3, .72), (-.16, .66), (-.22, .86), (-.24, 1.04), (0, 1.16), (.24, 1.04), (.22, .86), (.16, .66), (.3, .72)]
    out = []
    for k, sign in ((0, 1), (1, -1), (2, 1), (3, -1)):
        for x, z in side:
            z = z if sign > 0 or abs(x) > .5 else 1.42 - z
            for _ in range(k):
                x, z = z, -x
            out.append((x, z))
    with at(0, 0, 1.15):
        slab(out, .26, mat("#1d6fb0", .16, coat=1, second="#e6b05a", stretch=(1.2, 1.2, 1.2), sharp=False), .035, smooth=True)
        slab(out, .10, mat("#b59a74", .9, bump=.3, grain=50), .01, smooth=True, y=.10)
    return {"turn": -26, "lean": 14, "size": 2.15, "float": .16}


def m20():
    fabric, s = mat("#7a1a2c", .5, wear=.3, sheen=.4, coat=.2), steel()
    def shape(u, v):
        a = u * TAU
        fold = abs((u * 8) % 1 - .5) * 2
        r = 1.18 * v ** .8 * (1 - .10 * (1 - fold ** 2) * v)
        return r * math.cos(a), r * math.sin(a), 1.20 + .92 * v ** 1.7 - .14 * (1 - fold ** 2) * v ** 2 + .05 * math.sin(a * 3) * v
    sheet(shape, fabric, 160, 40, .012, v=(.03, 1))
    for i in range(8):
        a = i / 8
        tube([Vector(shape(a, k / 8)) * 1.0 + Vector((0, 0, -.022)) for k in range(1, 9)], .014, s, smooth=True)
        tip = shape(a, 1)
        ball(*tip, .03, s)
        far, near = shape(a, .5), (0, 0, .92)
        tube([near, far], .010, s, smooth=False)
    cyl(0, 0, .28, .03, 1.1, s)
    cyl(0, 0, .88, .055, .09, plastic("#141417"))
    tube([(0, 0, .42), (0, 0, .15), (.03, 0, .0), (.17, 0, -.10), (.32, 0, .0), (.35, 0, .14)], .058, wood("#6a3a1c", "#381c0c"))
    return {"turn": 0, "lean": 12, "size": 2.25, "float": .08}


def m21():
    b, t = mat("#2d5f4a", .16, coat=1, second="#174032", stretch=(1.2, 1.2, 5)), mat("#e0a83c", .7, bump=.3, grain=60)
    with at(0, 0, 1.1):
        slab(circle(1.0), .16, b, .04, holes=[circle(.115, .2 * a, .2 * c, 20) for a in (-1, 1) for c in (-1, 1)])
        ring(0, -.06, 0, .90, .10, b, rx=90)
        ring(0, -.07, 0, .52, .025, b, rx=90)
        for k in (-1, 1):
            for j in (-.03, .0, .03):
                tube([(.2 * k + j, .08, -.2), (.2 * k + j, -.12, -.17), (.2 * k * .3 + j, -.15, 0), (-.2 * k + j, -.12, .17), (-.2 * k + j, .08, .2)], .022, t)
        tube([(.2, .08, -.2), (.35, -.2, -.45), (.8, -.35, -.55), (1.05, -.3, -.95), (.7, -.45, -1.1), (.95, -.6, -1.12)], .020, t)
    return {"turn": -24, "lean": -10, "size": 2.1}


def m22():
    w, paint_ = wood("#b27a44", "#8a5429", "x"), paint("#e9e2d0", .4)
    for z, y, d in ((.62, -.42, .52), (1.32, .16, .52)):
        box(0, y, z, 1.45, d, .09, w, .02)
        for i in range(4):
            box(0, y - .16 + i * .107, z + .088, 1.25, .022, .008, rubber(), 0)
    for k in (-1, 1):
        with at(.62 * k, 0, 0, rz=90):
            slab([(.42, 0), (.42, 1.32), (-.08, 1.32), (-.16, .62), (-.66, .62), (-.66, 0), (-.50, 0), (-.36, .34), (.12, .34), (.26, 0)], .10, paint_, .015)
    cyl(-.6, .40, .30, .035, 1.2, steel(), axis="x")
    return {"turn": -28, "size": 2.0}


def m23():
    rng = random.Random(23)
    lathe([(0, .05), (.42, .05), (.44, 0), (.50, .04), (.64, .66), (.72, .66), (.74, .72), (.74, .88), (.70, .90)], terracotta(), thick=.05)
    lathe([(0, .80), (.66, .80)], mat("#1e120a", .95, bump=1, grain=30))
    green, pale = mat("#1f7a43", .32, coat=.4, soft=.2, second="#0f4d2a", stretch=(1, 1, 5)), mat("#c8d86a", .4, coat=.3)
    for i in range(13):
        a, reach, tall = i * 2.4 + rng.uniform(-.2, .2), .28 + .52 * (i % 4) / 3 + rng.uniform(0, .1), 1.75 - .62 * (i % 4) / 3 + rng.uniform(-.1, .15)
        twist = rng.uniform(-.7, .7)
        def blade(u, v, a=a, reach=reach, tall=tall, twist=twist):
            wide = .155 * math.sin(math.pi * min(1, .16 + v * .84)) ** .7 * (1 - v ** 6) + .004
            out, up = .10 + reach * v ** 1.8, .78 + tall * v - .25 * reach * v ** 3
            side, turn = (u - .5) * 2 * wide, a + math.pi / 2 + twist * v
            dip = -.05 * (1 - (2 * u - 1) ** 2)
            return out * math.cos(a) + side * math.cos(turn), out * math.sin(a) + side * math.sin(turn), up + dip
        sheet(blade, green, 10, 30, .02)
        for edge in ((0, .13), (.87, 1)):
            sheet(blade, pale, 2, 30, .026, u=edge)
    return {"turn": 0, "size": 2.3}


def m24():
    b, k = mat("#1b1c21", .3, .9, wear=.4, bump=.25, grain=50), chrome()
    with at(rx=62, rz=34):
        lathe([(0, 0), (.27, 0), (.30, .04), (.30, 1.5), (.33, 1.56), (.34, 1.62), (.52, 2.05), (.55, 2.10), (.55, 2.32), (.52, 2.36), (.50, 2.33)], b)
        for i in range(9):
            ring(0, 0, .2 + i * .1, .30, .016, b)
        lathe([(.0, 2.02), (.2, 2.06), (.42, 2.18), (.49, 2.3)], k, smooth=True)
        lathe([(0, 2.31), (.5, 2.31)], glass())
        ball(0, 0, 2.14, .11, neon("#fff0c8", 60))
        box(0, -.31, 1.05, .14, .07, .26, plastic("#e0402e"), .03)
        ring(0, 0, 1.6, .335, .02, brass())
        ring(0, 0, 2.21, .552, .016, brass())
    return {"turn": 0, "size": 2.35}


def spool(x, y, z, code, s=1, rx=0, ry=0):
    with at(x, y, z, rx=rx, ry=ry, s=s):
        w = wood("#d9b27c", "#b88a52")
        for h in (0, .46):
            cyl(0, 0, h, .19, .06, w)
        cyl(0, 0, .06, .15, .40, mat(code, .45, sheen=.5, bump=.2, grain=20))
        for i in range(11):
            ring(0, 0, .08 + i * .036, .152, .019, mat(code, .45, sheen=.5))


def m25():
    tin, g = mat("#10306e", .16, .5, coat=1), gold()
    lathe([(0, .0), (1.08, .0), (1.10, .04), (1.10, .66)], tin, thick=.03)
    for h in (.05, .55, .66):
        ring(0, 0, h, 1.112, .022, g)
    for i in range(18):
        a = i * TAU / 18
        with at(1.105 * math.sin(a), -1.105 * math.cos(a), .30, rz=math.degrees(a)):
            slab(star(4, .13, .035), .02, g, .005)
    codes = ("#e23b3b", "#f2b632", "#2fa36b", "#3a7be0", "#e86aa8", "#f07a2a", "#8a58d8", "#f2ead8", "#25b7c4")
    lathe([(0, .30), (1.05, .30)], mat("#0b1c40", .5))
    for i in range(9):
        a = i * TAU / 8
        r = .66 if i < 8 else 0
        spool(r * math.cos(a), r * math.sin(a), .34 + .06 * (i % 3), codes[i], 1.35, rx=(i % 3 - 1) * 14, ry=(i % 2 * 2 - 1) * 9)
    with at(.18, .92, .66, rx=-104, ry=8):
        lathe([(0, .10), (1.0, .10), (1.12, .06), (1.15, 0), (1.15, -.14)], tin, thick=.03)
        ring(0, 0, .0, 1.155, .022, g)
        ring(0, 0, .105, .86, .014, g)
    with at(.18, .82, 1.62, rx=-14, ry=8):
        slab(star(8, .60, .30), .03, g, .008)
        slab(star(8, .34, .16), .05, mat("#f6e7c0", .3, .6), .008, y=-.02)
    tube([(.55, -.6, 1.15), (.9, -1.0, .75), (1.15, -1.0, .2), (.8, -1.15, .03), (.3, -1.25, .05)], .016, mat(codes[0], .5))
    with at(-.35, -.55, .95, rx=20, ry=-30):
        tube([(0, 0, 0), (0, 0, .75)], [.004, .016], chrome())
    return {"turn": 0, "size": 2.15}
