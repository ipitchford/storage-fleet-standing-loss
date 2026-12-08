# AI index: Storage fleets and standing loss: when a few virtual batteries can replace many

Without leakage three model batteries can stand in exactly for a whole fleet; with any leakage, the number needed grows with the planning horizon. Version 0.1.0-candidate, DOI [10.5281/zenodo.24981445](https://doi.org/10.5281/zenodo.24981445) (concept DOI 10.5281/zenodo.24981444). Author: Anonymous. Unrefereed research candidate; internal AI-assisted checking only.

## Context
Grids now contain very large numbers of batteries: grid-scale units, home batteries, electric vehicles and thermal stores. Market and planning models cannot carry one set of variables per device, so planners replace a fleet by a few virtual batteries. The replacement is exact when the small model can follow every aggregate charging and discharging schedule the real fleet can, and nothing more. The paper asks how many virtual batteries of the same physical kind an exact replacement needs, and finds that the answer turns on standing loss: the share of stored energy that leaks away in each interval, described by a retention factor gamma.

## Claims and where they are checked

| Claim | Paper location | Evidence in this package |
|---|---|---|
| Lossless finite basis: an initially empty symmetric-port fleet with durations at most three intervals is exactly equivalent to at most three stores, every horizon, every fleet size | Theorem 1, Section 3 | written proof; three-store construction on 40 random lossless fleets in [code/indep_checks.py](code/indep_checks.py), output [code/results/indep_checks.txt](code/results/indep_checks.txt) |
| Standing-loss lower bound: for every N an empty N-store fleet needs at least N same-retention stores, with arbitrary replacement port limits, capacities and initial stock | Theorem 3, Section 4 | written proof; exact checks of ramps, knots and curvature for nine retentions and N = 2, 3, 4, and an exhaustive search over 6,054 replacement pairs ([code/indep_checks.py](code/indep_checks.py)) |
| The witness horizon grows linearly in N; worst-case count grows with the horizon; witness horizons and bounds at 48, 168 and 8,760 intervals | Corollary 4, Table 2 | integer arithmetic in [code/witness_horizons.py](code/witness_horizons.py), output [code/results/witness_horizons.txt](code/results/witness_horizons.txt) |
| Fixed-horizon finite basis independent of fleet size; computed upper bounds (Table 3, Figure 1 left) | Lemma 5, Theorem 6, Section 5 | written proof; rational enumeration of all bases in [code/fixed_horizon_counts.py](code/fixed_horizon_counts.py) with [code/breakpoints.py](code/breakpoints.py), output [code/results/fixed_horizon_counts.txt](code/results/fixed_horizon_counts.txt) |
| T stores suffice at horizon T for every T when gamma <= 1/2 | Conjecture 7 | NOT proved; supported only by the computed cases T <= 6 (and T = 7 for gamma = 1/2) |
| Time-scaled lossless planning model: always feasible, keeps the fraction gamma^(T-1) of an empty fleet's flexibility, absolute error bound, served-energy guarantee | Theorem 8, Proposition 9, Theorem 10, Section 6 | written proofs; planning maps and both sharpness examples checked exactly in [code/indep_checks.py](code/indep_checks.py); quoted values in [code/results/quoted_numbers.txt](code/results/quoted_numbers.txt) |
| Rational port-ratio compiler with certified inner and outer models; type bounds 405 (efficiency 0.9) and 364,540,500 (0.9001) | Proposition 11, Section 7 | written proof; [code/pipeline/compiler.py](code/pipeline/compiler.py); [code/quoted_numbers.py](code/quoted_numbers.py) |
| Store counts from the EIA-860 inventory (Table 4) and the California, Texas and New England counts | Section 8 | [code/pipeline/count_slice.py](code/pipeline/count_slice.py), output [code/results/count_slice.txt](code/results/count_slice.txt); inventory totals [code/results/inventory_summary.txt](code/results/inventory_summary.txt) |
| Exact optimal-schedule brackets for 277 Californian batteries | Section 8 | [code/certificates/verify_exact_bracket.py](code/certificates/verify_exact_bracket.py) (rational arithmetic, weak duality, convexity; input hashes checked), outputs [code/results/certificate_eta9001.json](code/results/certificate_eta9001.json) and [code/results/certificate_lossless.json](code/results/certificate_lossless.json) |

The proofs carry the general claims; the computations are exact checks on finite instances and supply the tables.

## Replay
From `code/`, run `python -B run_all.py --full` (Python 3.10 or later; numpy for the store counts and Matplotlib for the figure; a little over two minutes). See [README.md](README.md), [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md) and [ENVIRONMENT.txt](ENVIRONMENT.txt). Recorded outputs are in [code/results/](code/results/).

## Related work
Mukhi, Loho and Abate describe exact aggregate flexibility by generalised polymatroids; Remark 4 of their arXiv version (2503.23458v2) notes an obstruction for leaky devices that concerns one representation of the feasible set, whereas Theorem 3 concerns the number of same-retention stores, and neither implies the other. Related approaches: Al Taha, Vincent and Bitar (multi-battery models for electric vehicles); Hao et al. and Zhao et al. (virtual battery models for thermostatic loads); Nazir et al. (union-based inner approximations); Evans, Tindemans and Angeli (served-energy policies and recovery guarantees); Angeli, Dong and Strbac (exact aggregate models); Öztürk et al. (comparison of approximation algorithms); Elsaadany and Almassalkhi (realisability). The floor-interpolation identity behind Theorem 1 is classical in discrete convex analysis (Murota and Shioura). No priority claim is made.

## Scope and limits
Idealised model: one connection point, no network limits, constant parameters. The lower bound is a worst case that needs long horizons and finely separated capacities; it says nothing about day-ahead models of typical fleets. Replacement stores with their own or time-varying retention are not covered. The fixed-horizon count is computed only for small horizons; the general pattern is a conjecture. The data application uses no standing loss and declared (not measured) operating assumptions; no operational, financial or emissions outcome is claimed. Unrefereed candidate.

## Assurance
Internal AI-assisted checking only: two five-role AI-assisted review panels of an earlier write-up and a verification review of the revision, two independent AI proof audits (the second on this manuscript, including the fixed-horizon theorem), independent exact rational and integer computations, exact certificate verification, and a clean replay of every computation at release. These are AI-assisted checks, not human peer review. Nobody was contacted. See [REVIEW.md](REVIEW.md) and [RESEARCH_GATES.json](RESEARCH_GATES.json).

## Licences
Text, figure, certificates, recorded outputs and documentation: CC0-1.0. Code: MIT (may also be treated as CC0). EIA data extracts: U.S. public domain (source: U.S. Energy Information Administration). Fonts embedded in the PDFs keep their own licences (GUST for Latin Modern, DejaVu; see licences/). See [LICENSE.md](LICENSE.md) and [licences/](licences/). Digests: [SHA256SUMS](SHA256SUMS).
