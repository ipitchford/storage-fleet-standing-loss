"""Figure 1: exact store counts against horizon, and the gamma^(T-1) retained scale."""
import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
res = json.load(open('results/fixed_horizon_counts.json'))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
a = ax[0]
Ts = list(range(2, 8))
pts1 = sorted((r['T'], r['upper_bound_stores']) for r in res if r['gamma'] == '1')
pts1 += [(7, 3)]  # Theorem 1: at most 3 for every horizon
a.plot([p[0] for p in pts1], [p[1] for p in pts1], color='0.2', lw=2, marker='^', label=r'no standing loss ($\gamma=1$): at most 3 at every horizon')
for g, col, mk in (('1/2', '#7E3F64', 'o'), ('4/5', '#2b6f8f', 's')):
    pts = sorted((r['T'], r['upper_bound_stores']) for r in res if r['gamma'] == g)
    a.plot([p[0] for p in pts], [p[1] for p in pts], marker=mk, color=col, label=rf'retention $\gamma={g}$: computed upper bound')
lb = [(T - 1) // 2 for T in Ts]
a.step(Ts, lb, where='post', color='#7E3F64', ls='--', label=r'retention $\gamma\leq 2/3$: proved lower bound')
a.set_xlabel(r'horizon $T$ (intervals)'); a.set_ylabel(r'bounds on stores needed ($E/\rho\leq 3$)')
a.set_title('Exact replacement: count grows with horizon only under loss', fontsize=10)
a.legend(fontsize=7.5, loc='upper left'); a.set_ylim(0, 14)
b = ax[1]
T = list(range(1, 721))
for g, col in ((0.9999, '#2b6f8f'), (0.999, '#7E3F64'), (0.99, '0.4')):
    b.plot(T, [g ** (t - 1) for t in T], color=col, label=rf'$\gamma={g}$ per interval')
b.set_xlabel(r'horizon $T$ (intervals)'); b.set_ylabel(r'guaranteed fraction $\gamma^{T-1}$')
b.set_title('Lossless planning model: retained scale', fontsize=10)
b.set_ylim(0, 1.02); b.legend(fontsize=7.5)
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else 'results/figure1.pdf', metadata={'Creator': None, 'Producer': None, 'CreationDate': None})
