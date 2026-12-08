"""Verify a storage objective bracket using Python's standard library only.

No optimisation package, published oracle implementation, compiler, floating
point tolerance, or canonical-decomposition theorem is needed here. A support
LP dual is checked directly. For one cyclic store, let c_t be control costs,
u_t = x_t - x_(t-1), x_0 = x_T = s, l_t <= u_t <= h_t,
and 0 <= x_t <= E. For arbitrary rational potentials lambda_t,

  c.u = sum((c_t-lambda_t)*u_t)
      + sum((lambda_t-lambda_(t+1))*x_t, t < T)
      + (lambda_T-lambda_1)*s.

Minimising each separate box term gives a lower bound. Equality at a feasible
vertex proves its optimality, by weak duality alone. The quadratic lower bound
then follows from the exact convex tangent inequality. The feasible physical
schedule supplies the upper bound.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def decode(values):
    return [F(v) for v in values]


def initial_fraction(plant_code, generator_id):
    raw = f"storage-20261208:{plant_code}:{generator_id}".encode()
    return F(100 + int.from_bytes(hashlib.sha256(raw).digest()[:8], 'big') % 801, 1000)


def objective(demand, factors, aggregate, scale):
    return sum(((d + k * u) / scale) ** 2
               for d, k, u in zip(demand, factors, aggregate)) / 2


def controls_and_check(E, p, q, s, states, charge, discharge, name):
    require(E > 0 and p > 0 and q > 0 and 0 <= s <= E, name + ': bad store')
    require(len(states) == len(charge) == len(discharge), name + ': wrong horizon')
    previous, controls = s, []
    for t, x in enumerate(states):
        u = x - previous
        require(0 <= x <= E, f'{name}: state {t} violates capacity')
        require(-p * discharge[t] <= u <= q * charge[t],
                f'{name}: control {t} violates its gated port')
        controls.append(u)
        previous = x
    require(previous == s, name + ': final stock differs from initial stock')
    return controls


def linear_dual_value(E, s, lower, upper, costs, potentials):
    require(len(lower) == len(upper) == len(costs) == len(potentials),
            'dual vectors differ in length')
    box = sum(min((c - lam) * lo, (c - lam) * hi)
              for c, lam, lo, hi in zip(costs, potentials, lower, upper))
    stocks = sum(min(F(0), (potentials[t] - potentials[t + 1]) * E)
                 for t in range(len(costs) - 1))
    return box + stocks + (potentials[-1] - potentials[0]) * s


def verify(certificate, source_root=None):
    require(certificate['schema'] == 'storage-exact-objective-bracket-v1', 'unknown schema')
    case = certificate['case']
    require(case['interval_hours'] == '1', 'this verifier covers one-hour intervals')
    require(case['retention'] == '1', 'this certificate assumes no standing loss')
    require(case['terminal_constraint'] == 'each final stock equals its initial stock',
            'unexpected terminal constraint')
    eta, gamma = F(case['eta_charge']), F(case['ratio_tolerance'])
    require(0 < eta <= 1 and gamma >= 1, 'invalid efficiency or ratio tolerance')
    original = certificate['original_stores']
    demand = decode(certificate['demand_mw'])
    T = len(demand)
    require(T == case['horizon_intervals'] and T >= 1, 'bad horizon')
    require(all(d > 0 for d in demand), 'demand is not positive')
    median = sorted(demand)[T // 2] if T % 2 else sum(sorted(demand)[T // 2 - 1:T // 2 + 1]) / 2
    charge = [1] * T if eta == 1 else [int(d < median) for d in demand]
    discharge = [1] * T if eta == 1 else [1 - g for g in charge]
    require(charge == certificate['charge_gate'] and discharge == certificate['discharge_gate'],
            'stored gates differ from the declared demand-median rule')
    factors = [1 / eta if c else F(1) for c in charge]
    require(decode(certificate['bus_factor']) == factors, 'incorrect bus conversion')

    # Verify the exact declared physical model, including the reproducible
    # initial-stock assumption, from the embedded observed inventory fields.
    stores = []
    ids = []
    for row in original:
        E = F(row['reported_energy_mwh'])
        p = F(row['reported_discharge_mw'])
        q = eta * F(row['reported_charge_mw'])
        s = E * initial_fraction(row['plant_code'], row['generator_id'])
        require([F(row[k]) for k in ('E', 'p', 'q', 's')] == [E, p, q, s],
                'original store does not match inventory/assumption')
        stores.append((E, p, q, s))
        ids.append((row['plant_code'], row['generator_id']))
    require(len(set(ids)) == len(ids) == case['original_stores'], 'duplicate/wrong store count')
    scale = sum(z[1] for z in stores)
    require(scale == F(certificate['normalising_power_mw']), 'normalising power mismatch')

    if source_root is not None:
        source_root = Path(source_root)
        for item in certificate['provenance']['input_files']:
            path = source_root / item['path']
            require(hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'input hash mismatch: ' + item['path'])
        inventory_path = source_root / certificate['provenance']['inventory_csv']
        with inventory_path.open(newline='') as f:
            rows = [r for r in csv.DictReader(f)
                    if r['balancing_authority_code'] == case['balancing_authority']]
        require(len(rows) == len(original), 'original inventory subset differs')
        for row, saved in zip(rows, original):
            for a, b in [('plant_code', 'plant_code'), ('generator_id', 'generator_id'),
                         ('energy_mwh', 'reported_energy_mwh'),
                         ('charge_mw', 'reported_charge_mw'),
                         ('discharge_mw', 'reported_discharge_mw')]:
                require(row[a] == saved[b], 'inventory field mismatch')
        with (source_root / certificate['provenance']['demand_csv']).open(newline='') as f:
            rows = [r for r in csv.DictReader(f) if r['case_id'] == case['case_id']]
        rows.sort(key=lambda r: int(r['hour_index']))
        require([int(r['hour_index']) for r in rows] == list(range(T)), 'missing demand interval')
        require([F(r['demand_mw']) for r in rows] == demand, 'source demand differs')
        require(rows[0]['utc_start'] == case['utc_start'] and rows[-1]['utc_end'] == case['utc_end'],
                'source window differs')

    # A physical feasible schedule is a primal witness for the original model.
    upper_states = certificate['upper_witness']['physical_states_mwh']
    require(len(upper_states) == len(stores), 'upper witness has wrong number of stores')
    upper_aggregate = [F(0)] * T
    for i, (store, path) in enumerate(zip(stores, upper_states)):
        u = controls_and_check(*store, decode(path), charge, discharge, f'original[{i}]')
        upper_aggregate = [a + b for a, b in zip(upper_aggregate, u)]
    upper = objective(demand, factors, upper_aggregate, scale)
    require(decode(certificate['upper_witness']['aggregate_usable_mwh']) == upper_aggregate,
            'physical aggregate differs from saved aggregate')

    # This tangent point need not be feasible. Convexity holds at every point.
    tangent = decode(certificate['lower_witness']['tangent_aggregate_usable_mwh'])
    require(len(tangent) == T, 'wrong tangent-point horizon')
    tangent_value = objective(demand, factors, tangent, scale)
    costs = [k * (d + k * a) / scale ** 2 for d, k, a in zip(demand, factors, tangent)]
    require(costs == decode(certificate['lower_witness']['gradient_per_mwh']), 'incorrect gradient')
    outer_stores = certificate['lower_witness']['outer_stores']
    require(len(outer_stores) == len(stores), 'outer witness has wrong number of stores')
    support = F(0)
    for i, ((E, p, q, s), row) in enumerate(zip(stores, outer_stores)):
        po, qo, ratio = F(row['p']), F(row['q']), F(row['ratio'])
        require(po >= p and qo >= q, f'outer[{i}] does not contain original ports')
        require(po / qo == ratio, f'outer[{i}] has wrong target ratio')
        rho = max(p / ratio.numerator, q / ratio.denominator)
        require((po, qo) == (ratio.numerator * rho, ratio.denominator * rho),
                f'outer[{i}] is not the declared rate enlargement')
        require(max((p / q) / ratio, ratio / (p / q)) <= gamma,
                f'outer[{i}] exceeds the declared ratio tolerance')
        u = decode(row['vertex_controls_mwh'])
        require(len(u) == T, f'outer[{i}] vertex has wrong horizon')
        state, states = s, []
        for value in u:
            state += value
            states.append(state)
        controls_and_check(E, po, qo, s, states, charge, discharge, f'outer[{i}]')
        potentials = decode(row['dual_potentials'])
        lower = [-po * g for g in discharge]
        upper_ports = [qo * g for g in charge]
        dual = linear_dual_value(E, s, lower, upper_ports, costs, potentials)
        primal = sum(c * v for c, v in zip(costs, u))
        require(dual == primal, f'outer[{i}] exact primal-dual costs differ')
        support += dual
    lower = tangent_value + support - sum(c * a for c, a in zip(costs, tangent))
    baseline = objective(demand, factors, [F(0)] * T, scale)
    require(lower <= upper <= baseline, 'inconsistent optimum bracket')
    expected = certificate['exact_results']
    for key, value in [('objective_lower', lower), ('objective_upper', upper),
                       ('absolute_gap', upper - lower), ('no_storage_objective', baseline),
                       ('linear_support_minimum', support), ('tangent_objective', tangent_value)]:
        require(F(expected[key]) == value, 'incorrect saved exact result: ' + key)
    decimals = certificate['outward_decimal_bracket']
    require(F(decimals['lower']) <= lower and F(decimals['upper']) >= upper,
            'decimal bracket was not rounded outwards')
    return {
        'verified': True,
        'case_id': case['case_id'],
        'eta_charge': str(eta),
        'ratio_tolerance': str(gamma),
        'stores': len(stores),
        'intervals': T,
        'physical_state_constraints_checked': len(stores) * T,
        'exact_primal_dual_equalities_checked': len(stores),
        'source_hashes_checked': source_root is not None,
        'outward_decimal_bracket': decimals,
        'objective_gap_float_for_display_only': float(upper - lower),
        'relative_objective_gap_float_for_display_only': float((upper - lower) / lower),
        'dependencies': 'Python standard library; Fraction exact arithmetic; weak duality and convexity',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('--source-root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--standalone', action='store_true',
                        help='verify the embedded declared model without checking external input files')
    args = parser.parse_args()
    certificate = json.loads(args.certificate.read_text())
    answer = verify(certificate, None if args.standalone else args.source_root)
    print(json.dumps(answer, indent=2))


if __name__ == '__main__':
    main()
