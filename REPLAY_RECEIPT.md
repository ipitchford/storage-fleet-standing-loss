# Replay receipt: storage-fleet-standing-loss 0.1.0-candidate

## Release replay (8 December 2026, 16:45:29Z to 16:47:45Z)
- Fresh copy of the approved candidate; working directory `code/`.
- Command: `python -B -O run_all.py --full` with `PYTHONOPTIMIZE=1`, so every child check also ran optimised (no check relies on `assert`); OMP/BLAS threads 1.
- Interpreter (printed inside the run): CPython 3.12.11 (macOS, Apple silicon) with numpy 2.3.5 and matplotlib 3.10.7.
- Result: 9 of 9 steps passed; "ALL CHECKS PASSED"; exit 0; 134.6 s wall, 95 MB peak memory.
- Outputs: every regenerated file in `code/results/` is byte-identical to the recorded one except (i) `fixed_horizon_counts.json`, which differs only in its solver run-time fields ("seconds"), and (ii) `figure1.pdf`, redrawn by Matplotlib with the same plotted values and a slightly different layout (version-dependent rendering). The shipped `figure1.pdf` and `code/results/figure1.pdf` are the recorded, approved files. No other file was created, changed or removed.

```
PASS  independent exact checks (lower-bound witness, three-store construction, planning maps)  (0.7 s)
PASS  fixed-horizon store-count bounds (Section 5 table)  (84.8 s)
PASS  witness horizons (Section 4 table)  (42.7 s)
PASS  quoted numbers  (0.1 s)
PASS  inventory totals  (0.1 s)
PASS  exact certificate, efficiency 9001/10000, tolerance 1001/1000  (0.4 s)
PASS  exact certificate, lossless compiled case  (0.3 s)
PASS  store counts from the EIA inventory (Section 8 table)  (3.8 s)
PASS  figure  (1.5 s)
ALL CHECKS PASSED
```

## Negative controls (same interpreter, -O)
- The lossless certificate with its decimal upper bound tightened to 67.003700000000 (below the exact upper end of the bracket): `ValueError: decimal bracket was not rounded outwards`, exit 1.
- `indep_checks.py` with the knot formula of the lower-bound witness shifted by one index: ramp and curvature checks fail, `CHECKS FAILED`, exit 1.

## After the replay
Only the DOI line on the title page of manuscript.tex, the rebuilt manuscript.pdf (latexmk/pdfTeX; text unchanged except the DOI line), a DOI paragraph in README.md, SHA256SUMS and the release records (AI_INDEX.md, CITATION.cff, .zenodo.json, RESEARCH_GATES.json, ENVIRONMENT.txt, this file, the CI workflow) changed. Code and recorded outputs are byte-identical to the replayed candidate.

## Continuous integration
GitHub Actions (`.github/workflows/verify.yml`, ubuntu-latest, CPython 3.12, numpy 2.3.5) checks SHA256SUMS, runs every check except the T = 7 enumeration and the figure, compares the outputs with the recorded ones byte for byte (the fixed-horizon text output against the recorded file without its two T = 7 lines), and runs the tightened-certificate negative control.
