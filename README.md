# Storage fleets and standing loss: when a few virtual batteries can replace many

Version 0.1.0-candidate. DOI: [10.5281/zenodo.24981445](https://doi.org/10.5281/zenodo.24981445) (all versions: [10.5281/zenodo.24981444](https://doi.org/10.5281/zenodo.24981444)).

Start with **manuscript.pdf**.

Grid planners often replace a large fleet of batteries by a handful of "virtual" batteries so that scheduling models stay small. The replacement is *exact* when the small model can follow precisely the same aggregate charging and discharging schedules as the real fleet, no more and no fewer. The paper asks how many virtual batteries of the same physical kind an exact replacement needs, and finds that the answer depends sharply on standing loss: the share of stored energy that leaks away in each interval, described by a retention factor γ.

The main results are:

- **No standing loss (γ = 1).** Every initially empty fleet whose stores have equal charge and discharge limits and fill in at most three intervals is exactly equivalent to at most three stores, for every horizon and every fleet size (Theorem 1, from a classical floor-interpolation identity).
- **Any standing loss (0 < γ < 1).** For every N there is an empty N-store fleet that no fleet of fewer than N stores with the same retention reproduces exactly, even when the replacement stores may have arbitrary unequal power limits, capacities and initial charge (Theorem 3). The distinguishing experiment is long: its horizon grows linearly in N, so the worst-case number of stores grows with the planning horizon (Corollary 4, Table 2).
- **Fixed horizon.** At any fixed horizon the number of stores needed by initially empty symmetric-port fleets with bounded duration does not depend on the fleet size (Theorem 6). Exact enumeration shows that T stores suffice at horizon T for retentions 1/3 and 1/2 at every horizon computed (T ≤ 6, and T = 7 for 1/2); that this holds for all T is stated as a conjecture.
- **Planning model.** A lossless model with inputs scaled by γ^(t−1) is always feasible for the leaky fleet. For an initially empty fleet it keeps at least the fraction γ^(T−1) of the fleet's flexibility; under common charging directions it keeps that fraction of served energy from any initial charge (Section 6).
- **Compiler and certificates.** A rational port-ratio compiler gives certified inner and outer models. For 277 Californian batteries on observed demand, two optimal-schedule brackets are verified in exact rational arithmetic (Section 8).

**What is not claimed.** The model is idealised: one connection point, no network limits, constant parameters. The lower bound is a worst case whose witnesses need long horizons and finely separated capacities; it does not say that typical fleets resist compression over a day-ahead horizon. Replacements with their own or time-varying retention are not covered. The data application uses no standing loss and declared (not measured) operating assumptions; no operational, financial or emissions outcome is claimed.

The research, proofs, computations and drafting were carried out with AI assistance. The manuscript has not been peer reviewed; `REVIEW.md` records the AI-assisted checking that was done. Author: Anonymous.

## Reproduce the checks

From `code/`:

~~~sh
python -B run_all.py          # all checks as recorded in results/ except the two T = 7 entries
python -B run_all.py --full   # adds the T = 7 enumeration for retentions 1/2 and 4/5
~~~

The core checks need only the Python standard library (3.10 or later). The store-count replay needs numpy and the figure needs Matplotlib; each step is skipped with a notice if its package is missing. BLAS/OMP threads are pinned to 1 and the steps run one at a time (a little over two minutes with `--full`; timings in `results/run_all.txt`). The steps are:

- `indep_checks.py`: exact rational checks of the lower-bound witness (target ramps and curvature for nine retentions and N = 2, 3, 4; the affine shift from unknown initial stock; an exhaustive search over 6,054 replacement pairs), of the three-store construction on 40 random lossless fleets, and of the planning-model maps and both sharpness examples.
- `fixed_horizon_counts.py` with `breakpoints.py`: enumeration of all bases of the one-store trajectory polytope in rational arithmetic, giving the bounds in Table 3.
- `witness_horizons.py`: the witness horizons and lower bounds of Table 2, in integer arithmetic.
- `quoted_numbers.py`, `inventory_summary.py`: other numbers quoted in the text.
- `certificates/verify_exact_bracket.py`: verifies both certificates against the hashed input files in `data/`, using only rational arithmetic, LP weak duality and convexity (no optimiser).
- `pipeline/count_slice.py` (with `compiler.py`, `canonical.py`): the store counts of Table 4 from the EIA inventory.
- `make_figure.py`: Figure 1.

To rebuild the PDF: `latexmk -pdf manuscript.tex` (it needs `figure1.pdf`).

## Files

- `manuscript.tex`, `manuscript.pdf`, `figure1.pdf`: the paper and its figure.
- `code/`: scripts, `results/` (recorded outputs), `certificates/` (the two exact certificates and their verifier) and `data/` (EIA-derived inputs and the optimiser outputs the certificates hash).
- `REVIEW.md`: the record of AI-assisted checking. It is not peer review.
- `LICENSE.md`, `licences/`: CC0 1.0 for text, figure and outputs; MIT for code; the font licences; the status of the EIA data.
- `SHA256SUMS`: digests of every other file.
