"""Recompute the store-count table (heterogeneous assumed starts, full reported capacity,
separate balancing-authority pools) from the EIA-860 inventory with the exact compiler."""
from collections import defaultdict
from fractions import Fraction as F
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compiler import load_inventory, make_stores, compile_fleet, proportional

rows = load_inventory()
groups = defaultdict(list)
for row in rows:
    groups[row['balancing_authority_code']].append(row)
cols = [('Exact eta=1', F(1), F(1)), ('Exact eta=0.9', F(9, 10), F(1)),
        ('Exact eta=0.9001', F(9001, 10000), F(1)), ('Inner eta=0.9001, Gamma=1.001', F(9001, 10000), F(1001, 1000))]
out = []
for minutes in (60, 30, 15, 5):
    rec = {'minutes': minutes, 'original': 0, 'proportional': 0}
    for name, eta, gam in cols:
        tot = 0; prop = 0; orig = 0
        for _, g in sorted(groups.items()):
            st = make_stores(g, minutes, eta, 'heterogeneous', F(1))
            tot += len(compile_fleet(st, gam, minutes=minutes).stores)
            prop += len(proportional(st)[0]); orig += len(st)
        rec[name] = tot; rec['proportional'] = prop; rec['original'] = orig
    out.append(rec); print(json.dumps(rec), flush=True)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else 'count_slice.json', 'w'), indent=1)

# Store counts of the three authority fleets used in the optimisation and certificates.
fleet = {}
for ba in ('CISO', 'ERCO', 'ISNE'):
    st = make_stores(groups[ba], 60, F(1), 'heterogeneous', F(1))
    st9 = make_stores(groups[ba], 60, F(9, 10), 'heterogeneous', F(1))
    st9001 = make_stores(groups[ba], 60, F(9001, 10000), 'heterogeneous', F(1))
    fleet[ba] = {'original': len(st), 'proportional': len(proportional(st)[0]),
                 'compiled_eta1': len(compile_fleet(st, F(1)).stores),
                 'compiled_eta0.9': len(compile_fleet(st9, F(1)).stores),
                 'inner_eta0.9001_G1.001': len(compile_fleet(st9001, F(1001, 1000), side='inner').stores),
                 'outer_eta0.9001_G1.001': len(compile_fleet(st9001, F(1001, 1000), side='outer').stores)}
    print(ba, json.dumps(fleet[ba]), flush=True)
json.dump({'table': out, 'authority_fleets': fleet}, open(sys.argv[1] if len(sys.argv) > 1 else 'count_slice.json', 'w'), indent=1)
