"""Exact arithmetic behind the numbers quoted in the paper (standard library only)."""
from fractions import Fraction as F
import math
out = []
def say(k, v): out.append(f"{k}: {v}"); print(out[-1])
for g in (F(9999, 10000), F(999, 1000)):
    say(f"gamma={g} gamma^47", f"{float(g**47):.10f}")
g = F(999, 1000)
for T in (24, 168, 720):
    say(f"gamma=999/1000 gamma^(T-1) T={T}", f"{float(g**(T-1)):.5f}")
# full-store radial factor gamma^(T-1)(1-gamma)/(1-gamma^T) at T=48
for g in (F(9999, 10000), F(999, 1000)):
    say(f"full-store alpha gamma={g} T=48", f"{float(g**47*(1-g)/(1-g**48)):.6f} (1/T = {1/48:.6f})")
# compiler precision example: equal bus power, duration 2.7 h, hourly
def K(n, m): # E/rho with p = n rho, q = m rho, E/p = 2.7
    return math.ceil(F(27, 10) * n)
for eta, (n, m) in ((F(9, 10), (10, 9)), (F(9001, 10000), (10000, 9001))):
    k = K(n, m); say(f"eta={eta} ratio {n}:{m} K", f"{k}; canonical bound K(K+3)/2 = {k*(k+3)//2:,}")
lam = min(F(10000, 9001) / F(10, 9), F(10, 9) / F(10000, 9001))
say("centre 10:9 at eta=0.9001 lambda, mu", f"{lam}, {1/lam}")
# least-denominator centre in [max r/G, G min r] for r = 10000/9001, G = 1001/1000
r, G = F(10000, 9001), F(1001, 1000)
lo, hi = r / G, G * r
best = next(F(n, m) for m in range(1, 100) for n in range(1, 1000) if lo <= F(n, m) <= hi)
say("least-denominator centre", best)
