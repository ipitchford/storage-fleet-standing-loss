"""Exact candidate breakpoints of e -> X_T(e) for one empty unit-port store with retention g.
X_T(e) = {x in R^T : 0<=x_t<=e, -1 <= x_t - g x_{t-1} <= 1, x_0 = 0}.
Every basis B gives basic solution x_B(e) affine in e, feasible on an interval I_B.
Between consecutive finite endpoints of the I_B, every support function is affine in e,
so X_T is Minkowski-linear there (parametric LP argument)."""
import sys, itertools
from fractions import Fraction as F

def rows(T, g):
    R = []  # (coeff dict, const, ecoef, tag)
    for t in range(T):
        R.append(({t: F(-1)}, F(0), F(0), ('A', t)))
        R.append(({t: F(1)}, F(0), F(1), ('B', t)))
        c = {t: F(1)}
        if t > 0: c[t-1] = -g
        R.append((c, F(1), F(0), ('C', t)))
        R.append(({k: -v for k, v in c.items()}, F(1), F(0), ('D', t)))
    return R

def solve(T, sel):
    # Gaussian elimination, rhs pairs (const, ecoef)
    M = [[r[0].get(j, F(0)) for j in range(T)] + [r[1], r[2]] for r in sel]
    n = T
    for col in range(n):
        piv = next((i for i in range(col, n) if M[i][col] != 0), None)
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        M[col] = [v / p for v in M[col]]
        for i in range(n):
            if i != col and M[i][col] != 0:
                f = M[i][col]
                M[i] = [a - f * b for a, b in zip(M[i], M[col])]
    return [(M[i][n], M[i][n+1]) for i in range(n)]

def interval(R, sol, lo, hi):
    a, b = lo, hi
    for (c, k0, k1, _) in R:
        # sum c_j x_j <= k0 + k1 e ; x_j = al + be e
        A0 = sum(v * sol[j][0] for j, v in c.items()) - k0
        A1 = sum(v * sol[j][1] for j, v in c.items()) - k1
        # A0 + A1 e <= 0
        if A1 == 0:
            if A0 > 0: return None
        elif A1 > 0: b = min(b, -A0 / A1)
        else: a = max(a, -A0 / A1)
        if a > b: return None
    return (a, b)

def candidates(T, g, K):
    R = rows(T, g)
    by_t = [[None, R[4*t], R[4*t+1]] for t in range(T)]
    port = [[None, R[4*t+2], R[4*t+3]] for t in range(T)]
    ends = set()
    for choice in itertools.product(range(9), repeat=T):
        sel = []
        for t, ch in enumerate(choice):
            a, p = by_t[t][ch // 3], port[t][ch % 3]
            if a: sel.append(a)
            if p: sel.append(p)
        if len(sel) != T: continue
        sol = solve(T, sel)
        if sol is None: continue
        I = interval(R, sol, F(0), K)
        if I is None: continue
        for v in I:
            if 0 < v < K: ends.add(v)
    return sorted(ends)

if __name__ == '__main__':
    T = int(sys.argv[1]); g = F(sys.argv[2]); K = F(sys.argv[3]) if len(sys.argv) > 3 else F(3)
    S = sum(g**k for k in range(T))
    Kp = min(K, S)
    c = [v for v in candidates(T, g, Kp)]
    knots = [sum(g**k for k in range(j)) for j in range(1, T+1)]
    extra = [v for v in c if v not in knots]
    print(f"T={T} g={g} saturation={S} ({float(S):.4f}) candidates<{float(Kp):.4f}: {len(c)}; "
          f"upper bound on stores: {len(c)+1}; non-knot candidates: {[str(v) for v in extra][:12]}")
