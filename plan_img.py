# Contact page: the real plan around the workshop and the weld that leads there, for wide screens, tablets and phones.
# writes site/img/plan-*.svg (streets), site/img/way-*.webp (rendered bead) and site/plan.json (paths and street names for build.py)
import json, math, sys
sys.path.insert(0, '/home/user/gtmec')
import seam_page
MAP = json.load(open('/home/user/gtmec/map.json'))  # metres from the workshop's point, x east, y south
SHOP = min(MAP['b'], key=lambda p: min(math.hypot(*q) for q in p))
WD = dict(primary=11, secondary=10, tertiary=8, unclassified=7, residential=7, service=4)
RC = (73.7, -19.8, 22.6)  # roundabout
BG, ROAD, EDGE, BLD, RAIL = '#0e1b2a', '#2b4157', '#0a1420', '#16283b', '#4a5f74'
line = lambda P, z='': 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in P) + z
def smooth(P):  # catmull-rom as cubics
    o = [tuple(P[0])]; Q = [P[0]] + list(P) + [P[-1]]
    for i in range(1, len(Q) - 2): o += [tuple(Q[i][k] + (Q[i + 1][k] - Q[i - 1][k]) / 6 for k in (0, 1)), tuple(Q[i + 1][k] - (Q[i + 2][k] - Q[i][k]) / 6 for k in (0, 1)), tuple(Q[i + 1])]
    return o
def curve(c, n=1): return f'M{c[0][0]:.{n}f} {c[0][1]:.{n}f}' + ''.join('C' + ' '.join(f'{x:.{n}f} {y:.{n}f}' for x, y in c[i:i + 3]) for i in range(1, len(c), 3))
def dense(c, n=120):
    o = []
    for i in range(0, len(c) - 3, 3):
        for j in range(n): u = j / n; o.append(tuple(sum(w * p[k] for w, p in zip(((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3), c[i:i + 4])) for k in (0, 1)))
    return o + [c[-1]]
def plan(X, Y, k, x0, y0, x1, y1):
    T = lambda P: [(X + x * k, Y + y * k) for x, y in P]; near = lambda P: any(x0 - 60 < x < x1 + 60 and y0 - 60 < y < y1 + 60 for x, y in P)
    s = f'<path d="{"".join(line(T(b), "Z") for b in MAP["b"] if b is not SHOP and near(T(b)))}" fill="{BLD}"/>'
    g = {}
    for kind, c, name, P in MAP['r']:
        if kind == 'road' and c in WD and not (c == 'primary' and name is None): g.setdefault(WD[c], []).append(curve(smooth(T(P)), 0))
    ring = f'<circle cx="{X + RC[0] * k:.1f}" cy="{Y + RC[1] * k:.1f}" r="{RC[2] * k:.1f}"'
    for e, c in ((5, EDGE), (0, ROAD)):
        s += f'<g fill="none" stroke="{c}" stroke-linecap="round" stroke-linejoin="round">' + ''.join(f'<path d="{"".join(g[w])}" stroke-width="{w * k + e:.1f}"/>' for w in sorted(g)) + f'{ring} stroke-width="{9 * k + e:.1f}"/></g>'
    r = ''.join(line(T(P)) for kind, _, _, P in MAP['r'] if kind == 'rail')
    s += f'<g fill="none"><path d="{r}" stroke="{RAIL}" stroke-width="{2.7 * k:.1f}"/><path d="{r}" stroke="{BG}" stroke-width="{1.4 * k:.1f}" stroke-dasharray="14 12"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{x1 - x0}" height="{y1 - y0}"><path fill="{BG}" d="M{x0} {y0}H{x1}V{y1}H{x0}Z"/>{s}</svg>'
# the way in from Bra: Via Don Luigi Orione, round the roundabout as the traffic goes, across Via Visconti Venosta, to the workshop's wall
WAY = [(420, 343.1), (320.1, 260.5), (250.8, 202), (197, 157.2), (153.9, 120.1), (133.4, 94.4), (124.3, 75.6), (112.5, 42.6), (103.5, 16)] + [(RC[0] + RC[2] * math.cos(math.radians(d)), RC[1] - RC[2] * math.sin(math.radians(d))) for d in range(0, 166, 15)] + [(46.5, -12.5), (37, -9.6), (25.5, -9), (12, -7), (-2, -3)]
def even(P, d):  # rounded, evenly spaced points, so the bead never kinks
    q = dense(smooth(P)); o = [q[0]]; L = 0
    for a, b in zip(q, q[1:]):
        L += math.dist(a, b)
        if L >= d: L = 0; o.append(b)
    o[-1] = q[-1]
    for _ in range(3): o = [o[0]] + [tuple((o[i - 1][k] + 2 * o[i][k] + o[i + 1][k]) / 4 for k in (0, 1)) for i in range(1, len(o) - 1)] + [o[-1]]
    return o
# size of the drawing, where the workshop's point is, pixels per metre, area drawn, the width of the weld, street names (x, y in metres, angle), size of the names
O, V, T, M = 'Via Don Luigi Orione', 'Via Visconti Venosta', 'Strada Vecchia Torino', 'Strada Tetti Milanesi'
ART = dict(
 wide=dict(w=1440, h=800, at=(980, 450, 2.2), box=(-700, 0, 2140, 800), bead=24, names=[(147, 78, 65, O), (84, 103, 55.5, V), (139, -66, -28, T), (-52, -96, -1, M)], f=16),
 mid=dict(w=900, h=1300, at=(470, 400, 1.9), box=(0, 0, 900, 1300), bead=22, names=[(48, 76, 0, V, 'end'), (139, -66, -28, T)], f=17),
 phone=dict(w=390, h=1100, at=(150, 402, 1.45), box=(0, 0, 390, 1100), bead=14, names=[(50, 82, 0, V, 'end')], f=12.5))
def run():
    J = {}
    for n, a in ART.items():
        X, Y, k = a['at']; open(f'/home/user/site/img/plan-{n}.svg', 'w').write(plan(X, Y, k, *a['box']))
        P = [(X + x * k, Y + y * k) for x, y in even(WAY, 5)]; n0 = next(i for i, p in enumerate(P) if p[0] < a['w'] + 60 and p[1] < 1000); end = P[-1]; c = smooth(P[n0:]); q = 1.6 if n != 'phone' else 2.6; h = {'wide': 800, 'mid': 800, 'phone': 640}[n]
        seam_page.bead(dense(c), a['w'], h, q, a['bead'], f'way-{n}.webp')
        J[n] = dict(w=a['w'], h=a['h'], ih=h, box=a['box'], bead=a['bead'], d=curve(c), end=[round(v, 1) for v in end], shop=line([(X + x * k, Y + y * k) for x, y in SHOP], 'Z'), name=[round(X - 32 * k), round(Y - 36 * k)], f=a['f'],
                    names=[[round(X + p[0] * k), round(Y + p[1] * k), p[2], p[3], p[4] if len(p) > 4 else 'middle'] for p in a['names'] if p[3]])
    json.dump(J, open('/home/user/site/plan.json', 'w'), ensure_ascii=False, indent=1)
run()
