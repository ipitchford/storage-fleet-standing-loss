"""Fixed-horizon exact store-count upper bounds (fixed-horizon finite-basis theorem and its table).
For each (T, gamma) list the candidate breakpoints of e -> X_T(e) in (0, min(3, S_T)) and the
resulting upper bound (#candidates + 1) on the number of same-retention stores that exactly
represent ANY initially empty symmetric-port fleet with E/rho <= 3 at horizon T.
Also report the lower bound floor((T-1)/2) of the paper's construction for gamma <= 2/3."""
import json, sys, time
from fractions import Fraction as F
from breakpoints import candidates

def run(grid):
    res = []
    for T, g in grid:
        t0 = time.perf_counter()
        S = sum(g**k for k in range(T)); Kp = min(F(3), S)
        c = candidates(T, g, Kp)
        knots = [sum(g**k for k in range(j)) for j in range(1, T + 1)]
        lb = (T - 1) // 2 if g <= F(2, 3) else None
        rec = {'T': T, 'gamma': str(g), 'saturation': str(S), 'candidates': [str(v) for v in c],
               'non_knot_candidates': [str(v) for v in c if v not in knots],
               'upper_bound_stores': len(c) + 1, 'lower_bound_stores': lb,
               'seconds': round(time.perf_counter() - t0, 1)}
        res.append(rec)
        print(f"T={T} gamma={g}: upper bound {rec['upper_bound_stores']}, lower bound {lb}, "
              f"non-knot candidates {rec['non_knot_candidates']}", flush=True)
    return res

if __name__ == '__main__':
    full = '--full' in sys.argv
    gs = [F(1, 3), F(1, 2), F(3, 5), F(2, 3), F(4, 5), F(9, 10)]
    grid = [(T, F(1)) for T in range(2, 7)] + [(T, g) for g in gs for T in range(2, 7)]
    if full: grid += [(7, F(1, 2)), (7, F(4, 5))]
    out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'results/fixed_horizon_counts.json'
    json.dump(run(grid), open(out, 'w'), indent=1)
