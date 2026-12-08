# Record of AI-assisted checking

This file records how the manuscript was checked. All of the checking was AI-assisted. **It is not peer review.** No human referee has assessed the paper. It lists the objections raised and what was done about each.

## What was done

1. **Structured multi-role review of the earlier technical write-up.** Two independent panels covered five roles: editor, methodology, domain specialist, energy-systems modelling perspective and devil's advocate. They worked from the earlier write-up, which stated the results with proofs in appendices. No step of the proofs was found to be false. The objections concerned the reading of the headline, scope, missing comparators, presentation, and dependence on material not included.
2. **Independent proof audits by a second AI system, two rounds.** Round 1 covered the four core items of the earlier write-up: the lower-bound witness for γ < 1, the three-store construction at γ = 1, the γ^(T−1) factor and its sharpness, and the two exact certificates. Round 2 covered this manuscript, including the new fixed-horizon theorem and every rewritten proof. The auditor was asked only for counterexamples and gaps, and it re-ran the code.
3. **Verification review of the revision.** A further AI review checked each first-round objection against the revised manuscript and listed residual items. All correctness-relevant residual items were fixed (see below).
4. **Independent exact computations.** These are in `code/`, with recorded outputs in `code/results/`. They were written separately from the original verification scripts and use rational or integer arithmetic throughout (see README).
5. **Replay of the original verification suite.** The 30 exact evidence groups that accompanied the earlier write-up were re-run in a fresh working copy with the standard library only; all passed. They are superseded by `code/` and are not included.
6. **Prior-art check.** Bibliographic records were checked against Crossref and arXiv. The arXiv version of Mukhi, Loho and Abate was read for its Remark 4. Only openly accessible sources were read.

## Objections and dispositions

### Correctness and scope of the claims

| Objection | Disposition |
|---|---|
| The headline ("a population-independent exact basis fails for every γ < 1"; "the count grows with the fleet") is a horizon effect: the witness horizon grows with N. At a fixed horizon a fleet-size-independent exact basis might exist. | Confirmed and proved. New Section 5: at each fixed horizon, a parametric-LP argument gives a finite exact basis for initially empty symmetric-port fleets (Lemma 5, Theorem 6). Exact enumeration bounds the count for small horizons (Table 3, Figure 1). The headline now says the count grows with the planning horizon (abstract, introduction, Corollary 4). |
| No upper bound on the fixed-horizon count. | Theorem 6 gives one; for retentions 1/3 and 1/2 every computed horizon (T ≤ 6, and T = 7 for 1/2) needs at most T stores. That this holds for every T at γ ≤ 1/2 is stated as Conjecture 7, not claimed. A general proof was attempted: two natural decompositions (clipping and tracking) were tested and fail, so the attempt was dropped. The growth rate for γ near 1 is listed as open. |
| The lower bound bites only at long horizons for battery-like retention. | Table 2 gives exact witness horizons and the proved lower bound at 48, 168 and 8,760 intervals. At retention 0.999 per interval the first nontrivial witness needs 5,487 intervals. The text says the theorem is a statement about exactness over long horizons, not about typical fleets or approximation error. |
| The data application uses no standing loss. | Stated in the abstract, the introduction, the lead-in to Section 8 and the limits. No leaky experiment was added. |
| The impossibility relies on replacement stores sharing the target's retention factor. | Stated in "What is not claimed" and as an open problem in Section 10; the text explains where the common slope γ^L is used. |
| "Must grow with T" needs a duration bound large enough: for K ≤ 1 one store suffices. | Corrected: growth is stated for the duration class K ≥ 3, with a remark on K ≤ 1. |
| Fixed-horizon summaries omitted the class (initially empty, symmetric ports, common retention). | Carried into the abstract, the introduction and the Section 5 opening. |
| The radial sharpness statement holds uniformly over port limits, not for each fixed store. | Restated accordingly (Theorem 8). |
| The γ^(T−1) flexibility fraction holds for initially empty fleets; with initial charge the factor is smaller. | Qualified in the abstract and introduction; the explicit factor α for charged fleets is in Theorem 8. The served-energy guarantee holds from any initial charge under common directions (Theorem 10). |
| The served-energy theorem did not define its value functions or policy class. | V_γ and V_inner, the policy class (causal, common directions, curtailment allowed) and the criterion are defined (Theorem 10). |
| The compiler formulas need positive port limits and an admissible rational centre. | Assumptions added (Proposition 11). |
| The empirical store counts relied on a reassembly bound proved only in an external document. | That bound is no longer used. Each reassembly is accepted only if it reduces to exactly the same canonical types and weights, which is checked for every cluster. |

### Positioning

| Objection | Disposition |
|---|---|
| Missing comparators: served-energy policies, dissipative generalised batteries, union-based inner approximations. | Evans, Tindemans and Angeli (2019, 2022), Hao et al. (2015), Angeli, Dong and Strbac (2024) and Nazir et al. (2018) added, with one sentence each on the relation (Section 9). One further suggested reference was not added because its bibliographic details were not confirmed. |
| The relation to the generalised-polymatroid obstruction for leaky devices was asserted, not explained. | Section 9 cites Remark 4 of the arXiv version and explains that it concerns one representation of the feasible set, while Theorem 3 concerns the number of same-retention stores; neither implies the other. |
| A critique of a related method depended on an unreproduced reading. | Removed. Section 9 makes no claim that either inner model dominates the other. |
| A non-standard source was cited for least-denominator rationals. | Removed; the construction is stated directly. |

### Presentation

| Objection | Disposition |
|---|---|
| Production narration, internal process material and a non-scholarly source entry. | Removed. The paper carries one AI-assistance statement. |
| Notation clashes (γ for retention and for the compiler tolerance; overloaded λ, R, T, L, A, B, C, δ/Δ); ASCII mathematics in appendices. | Rewritten as one LaTeX paper with a notation table: Γ for the tolerance, π_t for dual potentials, ε_T for the absolute error, separate symbols elsewhere. |
| Results stated several times; separate reference lists. | One paper, one proof per result, one bibliography. Each section opens with a one-line signpost. |
| Undefined terms for non-specialists. | Plain-language introduction (why aggregation matters, what is new, what is not claimed) and short definitions of ports, Minkowski sum, support function, radial factor and causal policy. |
| Solver timing comparisons rested on few repetitions. | Removed; the paper makes no run-time claim. |
| The lossless certificate's gap was shown without its width. | Both gaps and relative gaps are stated. |

### Declined or left open

- No worked numerical example of the curvature argument was added; Table 2 and the indexed proof were judged sufficient.
- Sensitivity of the store counts to empty versus heterogeneous starting stocks is not shown.
- Replacements with their own or time-varying retention remain open (Section 10).
- Conjecture 7 is not proved.

## Results of the independent computations

- Lower-bound witness: ramps, knots and curvature for nine retentions and N = 2, 3, 4; the affine shift from unknown initial stock; random asymmetric replacements; an exhaustive search over 6,054 replacement pairs. No failure.
- Three-store construction at γ = 1: 40 random fleets decomposed into at most three stores; aggregate sets and lifts checked. No failure.
- Planning maps: containment, the factor α, and both sharpness examples, exactly.
- Fixed-horizon enumeration: all 35 saved computations reproduced exactly by the second-round audit, which also confirmed completeness against an unpruned enumeration for T ≤ 4.
- Witness horizons: every Table 2 entry recomputed in integer arithmetic.
- Certificates: both verified with input hashes checked (13,296 state constraints and 277 primal–dual equalities each). Brackets 67.427971819160 to 67.427972233287 (efficiency 0.9001, tolerance 1.001) and 67.003696431465 to 67.003702604222 (lossless).
- Store counts: Table 4 and the California, Texas and New England counts reproduced from the inventory; the audit exercised the reassembly check in 2,280 cluster compilations.

These are checks of the stated mathematics and of the supplied frozen inputs. They do not independently re-extract the EIA files.
