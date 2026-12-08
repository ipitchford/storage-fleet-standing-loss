"""Run every check behind the paper and record outputs in results/.

Usage (from this folder):  python run_all.py [--full]
Core checks need only the Python standard library (3.10+). The store-count replay needs
numpy and the figure needs matplotlib; each is skipped with a notice if missing.
BLAS/OMP threads are pinned to 1 and steps run one at a time.
"""
import os, subprocess, sys, time, importlib.util
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
os.makedirs('results', exist_ok=True)
py = sys.executable; full = '--full' in sys.argv
steps = [
    ('independent exact checks (lower-bound witness, three-store construction, planning maps)',
     [py, '-B', 'indep_checks.py'], 'results/indep_checks.txt', None),
    ('fixed-horizon store-count bounds (Section 5 table)',
     [py, '-B', 'fixed_horizon_counts.py'] + (['--full'] if full else []), 'results/fixed_horizon_counts.txt', None),
    ('witness horizons (Section 4 table)', [py, '-B', 'witness_horizons.py'], 'results/witness_horizons.txt', None),
    ('quoted numbers', [py, '-B', 'quoted_numbers.py'], 'results/quoted_numbers.txt', None),
    ('inventory totals', [py, '-B', 'inventory_summary.py'], 'results/inventory_summary.txt', None),
    ('exact certificate, efficiency 9001/10000, tolerance 1001/1000',
     [py, '-B', 'certificates/verify_exact_bracket.py', 'certificates/CISO_20260115_eta9001_10000_g1001_1000_exact_bracket.json', '--source-root', 'data'],
     'results/certificate_eta9001.json', None),
    ('exact certificate, lossless compiled case',
     [py, '-B', 'certificates/verify_exact_bracket.py', 'certificates/CISO_20260115_eta1_1_g1_1_exact_bracket.json', '--source-root', 'data'],
     'results/certificate_lossless.json', None),
    ('store counts from the EIA inventory (Section 8 table)',
     [py, '-B', 'pipeline/count_slice.py', 'results/count_slice.json'], 'results/count_slice.txt', 'numpy'),
    ('figure', [py, '-B', 'make_figure.py', 'results/figure1.pdf'], 'results/figure.txt', 'matplotlib'),
]
failed = []
for name, cmd, out, need in steps:
    if need and importlib.util.find_spec(need) is None:
        print(f"SKIP  {name} ({need} not installed)"); continue
    t0 = time.perf_counter()
    with open(out, 'w') as f:
        rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
    print(f"{'PASS' if rc == 0 else 'FAIL'}  {name}  ({time.perf_counter() - t0:.1f} s) -> {out}", flush=True)
    if rc: failed.append(name)
print('ALL CHECKS PASSED' if not failed else f'FAILED: {failed}')
sys.exit(1 if failed else 0)
