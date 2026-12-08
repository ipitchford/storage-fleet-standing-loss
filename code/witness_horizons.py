"""Witness horizon of the standing-loss lower bound (exact integer arithmetic on rationals)."""
from fractions import Fraction as F
def L_of(g):
    if g <= F(2,3): return 1
    if g < F(3,4): return 3
    k = 1
    while g**(2*(k+1)+1) >= F(1,3): k += 1
    return 2*k+1
def horizon(g, N):
    return 2*N+1 if g <= F(2,3) else 2 + L_of(g)*(2*N+1)
def lb(g, T):
    if g <= F(2,3): return max(0, (T-1)//2)
    L = L_of(g); return max(0, (T-2-L)//(2*L))
print("gamma, L, T(N=2), T(N=5), lower bound at T=48, T=168, T=8760; gamma^(T-1) at T(N=2)")
for g in (F(1,2), F(2,3), F(4,5), F(9,10), F(99,100), F(999,1000), F(9999,10000)):
    T2 = horizon(g, 2)
    print(g, L_of(g), T2, horizon(g, 5), lb(g, 48), lb(g, 168), lb(g, 8760), f"{float(g)**(T2-1):.4g}")
