# What was verified

This is an internal research record by Codex for Fermi. The reference repository and arguments were known to the integrator. The two initial agents received the [same facts](ideas/input.md) with different strategy instructions. Agent outputs retain their original language. A separate internal reviewer read the first version of the pinning argument, then checked the reserve argument and code. These are not referee reports. No complete solution to unrestricted Exact Matching is claimed.

## Quick replay

Python 3.13 and NetworkX 3.6.1 were used. Run inside this directory.

~~~sh
python3 -B -m unittest -v test_transfer
python3 -B replay.py
python3 -B verify_projection.py
python3 -B barrier.py
~~~

`replay.py` verifies the saved inputs, output order and summary totals. Add `--full` to recompute all parity and reserve cases sequentially and compare every recorded field. The actual full runs used four CPU workers per job on a Windows workstation. Only code, finite synthetic cases, and verification scripts were staged. The two manifests can be regenerated with `python3 -B make_cases.py` and `python3 -B verify_reserve.py`. Each manifest item is independent. The runner called the corresponding script with an input JSON path and a fresh output directory. Results are in manifest order.

To run the optional upstream test on a trusted checkout of [437bec55](https://github.com/fermionoid/deterministic-exact-matching/tree/437bec55d3589f12e4ea5d81da67498deda4eb65), set `EM` to its root and run

~~~sh
PYTHONPATH="$EM/research" python3 -B upstream.py
python3 -B bridge.py "$EM/cases/square.json"
~~~

The local upstream files used for the test match the pinned commit's blobs for fixed_group.py and mod3.py. The direct query is conditional on the callback for negative replies. On six chain graphs all 77 answers agreed with enumeration. For the 16 petal targets, six came from the two extrema alone, one directly from the modular witness, four from correcting it and five from an absent residue. These examples are selected to exercise the code. They are not a random sample of difficult problems.

## Parity envelope and witness recovery

[worker.py](worker.py) uses an independent exact-cover recursion. It verifies the gcd, the parity ranges, every constructed witness and the lack of false negatives. To check the one-ended promise it merges connected components of the union of two matchings by a different algorithm. Finite results in [verified.json](verified.json) correspond to [manifest.json](manifest.json).

| Family | Boards | Matchable | All targets settled among matchable | One-end gain test satisfied |
|---|---:|---:|---:|---:|
| Every labelled 1×1, 2×2 and 3×3 board, both colors allowed in a cell | 262,404 | 237,297 | 237,297 | 207,669 |
| Doubly sorted 4×4 boards, cells absent, red or blue | 250,841 | 226,396 | 224,030 | 192,252 |
| Doubly sorted complete 5×5 boards, one color per cell | 24,520 | 24,520 | 16,561 | 547 |
| Seeded random boards with 6 to 9 rows, planted permutation | 6,400 | 6,400 | 5,064 | 3,246 |
| Total | 544,165 | 494,613 | 482,952 | 403,714 |

Doubly sorted means lexicographically nondecreasing rows and columns. The lexicographically smallest row-major representative in each orbit has this property. Representatives can repeat up to isomorphism, and solver tie choices may depend on the labelling. The tests do not establish a success rate on every labelling. The generator over two-color cells can produce parallel alternatives. Values in the table are graph counts, not independent statistical trials.

The solver returned 1,356,720 verified witnesses. Among unresolved targets 15,036 were feasible and 95 were infeasible, so treating all unknowns as either yes or no would be unsafe. Every board satisfying the one-end test was settled, including constant-cost boards. The 12 separate ring tests in this first run used the version **without** bonuses. The augmented examples are checked separately in [barrier.py](barrier.py).

## One-anchor reserve

[verify_reserve.py](verify_reserve.py) enumerates perfect matchings independently by the partner of the first unused vertex. Its finite oracle checks claimed witnesses and negative decisions. It also examines gains of cycles in symmetric differences using the same flip extractor as the implementation. The latter is a consistency check, not an independent algorithm for the decomposition.

- All 4,096 labelled four-vertex choices (absence, either color or both per pair) were tried at d=1 and d=2, for 8,192 runs. Full search was enabled. No disagreements.
- 2,160 generated instances with 6, 8 or 10 vertices, including nonbipartite inputs. Six vertices use full search. Larger instances use depth zero or one. On 489 instances the cap left at least one count undecided. There were 826 undecided feasible targets and 26 undecided infeasible targets. No wrong definite answer was observed.
- For 15 petal instances with d in {3,4,5} and t in {3,4,5,10,16}, depth one returned the stated spectrum. These use supplied anchors and the explicit formula. Small petal instances also underwent direct enumeration in the regression tests.

Run history on 17 December 2026:

1. `em-transfer-20261217-01` completed 70/70 items for parity.
2. `em-reserve-20261217-01` completed 34/35. At t=3,d=5 the answer set was already exact, but the reserve check unnecessarily required four cycles when there were three. The lower bound on surviving reserves must be truncated at zero. That suffices when H=1.
3. `em-reserve-20261217-02` completed 35/35 after the correction. See [intermediate results](reserve-verified.json) and code at 77ff5db.
4. `em-reserve-20261217-03` completed 35/35 after an early full-interval check and input validation change. [Final results](reserve-final.json) use the same [manifest](reserve-manifest.json). Early exits reduce the number of times the conflict certificate is computed. The earlier runs are not added to the sample size.

## Local formal checks

[Lean 4.37.0](Lift.lean) with Init only, checked on macOS arm64 and Windows x64. Both executions returned success, with only propext, Classical.choice and Quot.sound in the six axiom reports.

~~~sh
lean -j1 -DwarningAsError=true Lift.lean
~~~

The statements check interval filling for packet summaries, the scaled lift, a two/three correction, parity subset selection, and the numerical implication of the lap count formula. No formalization of the graph model, blossom optimization, decomposition into packets, matching algorithms, or runtime is implied.

## Projection and obstruction checks

[verify_projection.py](verify_projection.py) tests 21,844 count vectors before padding, 22,146 legal projection instances in total including the random suite, eight sharpness examples and two directions of a matching lift. [pinning.md](pinning.md) gives the exact bounds checked on the augmented ring.
