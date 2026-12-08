"""Totals quoted in Section 8 (standard library only)."""
import csv, collections
from fractions import Fraction as F
rows = list(csv.DictReader(open('data/baseline/data/eia860_2025_operating_batteries.csv')))
print('records', len(rows))
for k in ('energy_mwh', 'charge_mw', 'discharge_mw'):
    print(k, float(sum(F(r[k]) for r in rows)))
by = collections.Counter(r['balancing_authority_code'] for r in rows)
print('largest authorities', by.most_common(4))
print('CISO total discharge MW', float(sum(F(r['discharge_mw']) for r in rows if r['balancing_authority_code'] == 'CISO')))
d = list(csv.DictReader(open('data/baseline/data/eia930_frozen_demand_windows.csv')))
print('demand observations', len(d), 'cases', sorted({r['case_id'] for r in d}))
print('all positive', all(F(r['demand_mw']) > 0 for r in d))
