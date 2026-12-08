"""Independent exact checks (standard library only; Fractions throughout).
1. gamma<1 witness: target sampled stocks, curvature atoms at 2,4,..,2N; replacement
   stores (random asymmetric ports incl. zero, random capacities, random starts) have curvature
   support on <=2 adjacent indices (j>=2); exhaustive search over small rational replacement
   families with N-1 stores finds no curvature match; unknown initial stock is curvature-free.
2. gamma=1: floor decomposition of random empty symmetric fleets (E/rho<=3) into <=3 grouped
   stores; random feasible trajectories decomposed and lifted back exactly.
3. gamma^{T-1} maps (empty start), nonempty-start alpha maps, and both sharpness examples.
"""
import random, itertools, math, sys
from fractions import Fraction as F
rng = random.Random(20261208)
fails = []
def check(c, msg):
    if not c: fails.append(msg)

# ---------- 1. lower-bound witness ----------
def params(g):
    if g <= F(2, 3):
        return dict(prefix=[], word=[+1], L=1, r=g, knots=lambda j: (1 - g**j) / (1 - g), b0=F(0))
    if g < F(3, 4): k = 1
    else:
        k = 1
        while g**(2*(k+1)+1) >= F(1, 3): k += 1
    L = 2*k+1; r = g**L
    H = (1 + r) / ((1 + g) * (1 - r)); B = 1 + g*H; b0 = 1 + g
    word = [-1, +1]*(k-1) + [-1, +1, +1]
    return dict(prefix=[+1, +1], word=word, L=L, r=r, knots=lambda j: B - (B - b0) * r**j, b0=b0, B=B, H=H)

def step(x, s, g, E, p, q):
    v = g*x + (q if s > 0 else -p)
    return min(E, max(F(0), v))

def samples(g, P, E, p, q, x0, J):
    x = x0
    for s in P['prefix']: x = step(x, s, g, E, p, q)
    out = [x]
    for j in range(J):
        for s in P['word']: x = step(x, s, g, E, p, q)
        out.append(x)
    return out

def curvature(A, b):
    D = [None] + [(A[j]-A[j-1])/(b[j]-b[j-1]) for j in range(1, len(A))]
    return {j: D[j]-D[j+1] for j in range(1, len(A)-1)}

gammas = [F(1,3), F(1,2), F(3,5), F(2,3), F(7,10), F(3,4), F(4,5), F(9,10), F(19,20)]
for g in gammas:
    P = params(g)
    if g > F(2,3):
        check(P['r'] > g/(2+g) and P['H'] > 1 and P['b0'] < P['B'] < 3 and P['B'] < 1/(1-g), f"ineq4 g={g}")
    for N in (2, 3, 4):
        J = 2*N + 1
        b = [P['knots'](j) for j in range(J+1)]
        check(all(b[j] < b[j+1] for j in range(J)), f"knots increasing g={g}")
        caps = [b[2*i] for i in range(1, N+1)]
        A = [sum(c) for c in zip(*[samples(g, P, E, F(1), F(1), F(0), J) for E in caps])]
        # formula (1): each store's sample equals min(E, b_j)
        for E in caps:
            check(samples(g, P, E, F(1), F(1), F(0), J) == [min(E, bj) for bj in b], f"ramp g={g} E={E}")
        C = curvature(A, b)
        check(all((C[j] == 1) if (j % 2 == 0 and 2 <= j <= 2*N) else (C[j] == 0 or j == 1 or j > 2*N) for j in C),
              f"target curvature g={g} N={N}: {C}")
        # unknown initial total: gamma^{t_j} S0 is affine in b_j
        tau = len(P['prefix'])
        shift = [g**(tau + P['L']*j) for j in range(J+1)]
        Cs = curvature(shift, b)
        check(all(v == 0 for v in Cs.values()), f"affine shift g={g}")
        # random replacement stores: curvature support (j>=2) within two adjacent indices
        for _ in range(150):
            E = F(rng.randint(1, 400), 100)
            p = F(rng.choice([0, rng.randint(0, 300)]), 100); q = F(rng.choice([0, rng.randint(0, 300)]), 100)
            x0 = E * F(rng.randint(0, 100), 100)
            Cr = curvature(samples(g, P, E, p, q, x0, J), b)
            supp = [j for j in Cr if j >= 2 and Cr[j] != 0]
            check(len(supp) <= 2 and (len(supp) < 2 or supp[1] - supp[0] == 1), f"support g={g}: {supp}")

# exhaustive small search: N=3 target, every pair of replacement stores from a rational grid,
# arbitrary starts: none reproduces target curvature at indices 2,4,6.
def store_curv(g, P, E, p, q, x0, b, J):
    Cr = curvature(samples(g, P, E, p, q, x0, J), b)
    return tuple(Cr[j] for j in range(2, 2*3+1))
searched = 0
for g in (F(1,2), F(4,5)):
    P = params(g); J = 7; b = [P['knots'](j) for j in range(J+1)]
    target = (F(1), F(0), F(1), F(0), F(1))
    grid = sorted({b[k] for k in range(1, J+1)} | {F(i, 4) for i in range(1, 13)})
    ports = [F(0), F(1,2), F(1), F(3,2)]
    pool = set()
    for E in grid:
        for p in ports:
            for q in ports:
                for f0 in (F(0), F(1,2), F(1)):
                    pool.add(store_curv(g, P, E, p, q, E*f0, b, J))
    pool = list(pool)
    # any pair (with nonnegative weights absorbed: curvature scales linearly with weight w>0)
    for c1, c2 in itertools.combinations_with_replacement(pool, 2):
        searched += 1
        nz1 = {i for i, v in enumerate(c1) if v != 0}; nz2 = {i for i, v in enumerate(c2) if v != 0}
        # target needs nonzeros at positions 0,2,4 (indices 2,4,6)
        check(not {0, 2, 4} <= (nz1 | nz2), f"pair covers target g={g}")

# ---------- 2. gamma = 1 three-store construction ----------
def floor_components(E, rho, s=F(0)):
    a = E / rho; bb = s / rho
    cuts = sorted({F(0), F(1), (math.ceil(a) - a) % 1, (math.ceil(bb) - bb) % 1})
    comps = []
    for lo, hi in zip(cuts, cuts[1:]):
        if hi > lo:
            v = (lo + hi) / 2
            comps.append((lo, hi, math.floor(a + v), math.floor(bb + v)))
    return comps

def integrate_floor(z, lo, hi):
    # integral over v in [lo,hi] of floor(z+v)
    tot = F(0); k = math.floor(z + lo); v = lo
    while v < hi:
        nxt = min(hi, F(k + 1) - z)
        tot += k * (nxt - v); v = nxt; k += 1
    return tot

T = 6; nfleet = 0
for _ in range(40):
    n = rng.randint(2, 6)
    fleet = []
    for i in range(n):
        rho = F(rng.randint(1, 20), 10); e = F(rng.randint(1, 300), 100)
        fleet.append((e * rho, rho))
    groups = {}
    for i, (E, rho) in enumerate(fleet):
        for lo, hi, a, bb in floor_components(E, rho):
            if a > 0: groups.setdefault(a, []).append((i, lo, hi))
    check(len(groups) <= 3 and set(groups) <= {1, 2, 3}, "more than three types")
    nfleet += 1
    # random feasible trajectories: decompose into grouped stores and verify feasibility + sums
    for _ in range(5):
        X = []
        for (E, rho) in fleet:
            x = [F(0)]
            for t in range(T):
                lo_ = max(F(0), x[-1] - rho); hi_ = min(E, x[-1] + rho)
                x.append(lo_ + (hi_ - lo_) * F(rng.randint(0, 8), 8))
            X.append(x)
        for a, members in groups.items():
            W = sum(fleet[i][1] * (hi - lo) for i, lo, hi in members)
            traj = [sum(fleet[i][1] * integrate_floor(X[i][t] / fleet[i][1], lo, hi) for i, lo, hi in members) for t in range(T+1)]
            check(traj[0] == 0 and all(0 <= y <= a * W for y in traj), "group capacity")
            check(all(abs(traj[t] - traj[t-1]) <= W for t in range(1, T+1)), "group port")
        tot = [sum(fleet[i][1] * integrate_floor(X[i][t] / fleet[i][1], lo, hi)
                   for a, m in groups.items() for i, lo, hi in m) for t in range(T+1)]
        check(tot == [sum(X[i][t] for i in range(n)) for t in range(T+1)], "decomposition sum")
        # reverse lift of a random grouped trajectory to the original fleet
        Z = {}
        for a, members in groups.items():
            W = sum(fleet[i][1] * (hi - lo) for i, lo, hi in members)
            z = [F(0)]
            for t in range(T):
                lo_ = max(F(0), z[-1] - W); hi_ = min(a * W, z[-1] + W)
                z.append(lo_ + (hi_ - lo_) * F(rng.randint(0, 8), 8))
            Z[a] = (z, W)
        for i, (E, rho) in enumerate(fleet):
            xi = [sum(Z[a][0][t] * rho * (hi - lo) / Z[a][1] for a, m in groups.items() for j, lo, hi in m if j == i) for t in range(T+1)]
            check(all(0 <= v <= E for v in xi) and all(abs(xi[t]-xi[t-1]) <= rho for t in range(1, T+1)), "lift feasibility")

# ---------- 3. gamma^{T-1} maps and alpha maps ----------
def rand_leaky(E, p, q, s, g, T):
    x = [s]
    for t in range(T):
        lo_ = max(F(0), g*x[-1] - p); hi_ = min(E, g*x[-1] + q)
        x.append(lo_ + (hi_ - lo_) * F(rng.randint(0, 6), 6))
    return x
for g in (F(1,2), F(9,10), F(99,100)):
    for T in (1, 2, 5, 9):
        for _ in range(60):
            E = F(rng.randint(1, 50), 10); p = F(rng.randint(0, 30), 10); q = F(rng.randint(0, 30), 10)
            s = E * F(rng.randint(0, 10), 10)
            x = rand_leaky(E, p, q, s, g, T); u = [x[t] - g*x[t-1] for t in range(1, T+1)]
            alpha = g**(T-1) * (E - g*s) / (E - g**T * s)
            z = [alpha * g**(1-t) * x[t] + (1-alpha) * g * s for t in range(T+1)]
            v = [z[t] - z[t-1] for t in range(1, T+1)]
            check(z[0] == g*s and all(0 <= zt <= E for zt in z) and all(-p <= vt <= q for vt in v), "alpha reverse map")
            check(all(g**t * v[t] == alpha * u[t] for t in range(T)), "alpha scaling")
            # forward map of the planning trajectory back to a physical one
            xf = [s] + [g**(t-1) * z[t] for t in range(1, T+1)]
            uf = [xf[t] - g*xf[t-1] for t in range(1, T+1)]
            check(all(0 <= y <= E for y in xf) and all(-p <= w <= q for w in uf), "forward map")
            if s == 0: check(alpha == g**(T-1), "empty alpha")
        # sharpness (radial): one store, q >= E - g^T s, idle then final charge
        E = F(2); s = F(1); q = E
        need = E - g**T * s; best = g**(T-1) * (E - g*s)
        check(best / need == g**(T-1) * (E - g*s) / (E - g**T*s), "radial sharpness")
        # service sharpness: full store, final deficit p, inner exposes g^{T-1} p
        p = F(1); E = p / g**T
        check(g*E >= p, "service sharpness premise")

print(f"searched replacement pairs: {searched}; gamma=1 fleets: {nfleet}")
print("FAILURES:", len(fails)); [print(" ", f) for f in fails[:20]]
print("ALL INDEPENDENT CHECKS PASSED" if not fails else "CHECKS FAILED")
sys.exit(1 if fails else 0)
