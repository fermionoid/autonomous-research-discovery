# Lifting a cheap residue witness using one pair of extrema

**Candidate result for independent review.** This is an offshoot of the [R5](ideas/R5.md) and [R6](ideas/R6.md) attempts. It uses a different promise from the [two-end gain bound](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/bounded-change.md). It borrows the idea of saving exchanges from the [earlier two-reserve argument](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/residue-window.md). There is no novelty claim. The construction does not invoke the proposed strict Δ theorem.

## Inputs and result

Use an undirected loopless red/blue graph with a perfect matching. Parallel edges of opposite colors are allowed. The cost is the number of red edges. Choose a minimum perfect matching A and maximum B, of costs a and b. One can supply them and verify optimality or use the pair found by an ordinary matching algorithm. Different optimal choices need not give the same guarantee.

Each cycle of A △ B can be flipped independently. Its gain from A is nonnegative. Let P be the positive cycles in that decomposition, W = b − a the sum of their gains, and d a positive integer at most the number of matched pairs. Ignore zero cycles. The test uses four integers.

* f counts members of P with gain d.
* H is the largest gain in P different from d, or 1 if none.
* For each A-alternating cycle with gain **not divisible by d**, charge the members of P sharing at least one vertex with it. The total charged gain is at most R and at most K charged members have gain d. The block test below computes safe upper bounds R,K without enumerating cycles.

Suppose

    max(0, f − (d−1)K) ≥ H−1.                                      (1)

Put U = (d−1)R and V = U + (d−1)H if P has any gain different from d, otherwise V = U. For a fixed d, R and H, all exact counts and one witness per count can be found in deterministic polynomial time under (1). The elementary endpoint search uses at most U units above a and max(0,V−1) below b. The exponent may grow with these bounds. K only enters the threshold. No bound is imposed on gains divisible by d away from the particular comparison A △ B. Neither extreme has to have bounded gains against every matching.

More precisely, for every feasible residue r modulo d let y be its **least attainable count**. Every count in that residue between y and b−V is feasible. A weak upper bound on R or a bad choice of extrema may make this statement vacuous.

## Why a small witness exists

Compare A to any matching of residue r and write the difference as disjoint flips. Remove any zero-residue subsequence of gains. With d or more remaining, d+1 partial sums give another collision. Thus fewer than d flips suffice, each with gain not divisible by d. All flips have nonnegative gain by minimality of A.

A single flip C has gain at most its charge. Otherwise C together with all untouched members of P improves on B. Consequently the trimmed matching has cost at most a+U. Starting with a cheapest witness, trimming cannot reduce its cost, so a cheapest witness also occurs in this short range. The argument uses **one common matching**, not independent witnesses for different moduli.

## A checkable conflict bound

Contract each edge of A to a separate vertex, retaining the two original endpoints in the edge data. Group the nonmatching edges by the biconnected blocks of the undirected underlying simple graph. A bridge gets its own block, all parallel copies on a pair stay together, and loops at a contracted vertex form their own block. A simple alternating cycle visits each contracted vertex at most once, so is contained in one block. This includes the single-loop and two-parallel-edge cases.

In each block include the reference edges of all its contracted vertices. Test for endpoint potentials satisfying p(u) + p(v) = w(uv) modulo d on every included edge. Propagate values from a root, trying its d possible residues. If potentials exist, each alternating flip there has zero residue because the endpoints cancel. If not, keep the block as active, without assuming it actually has a nonzero-residue flip.

For each active block charge **all** members of P meeting its contracted vertices. Take R and K as the respective maxima, both zero for no active block. The core consists of A and the nonmatching edges of the active blocks. The proof above shows that the minimum of each attainable residue is unchanged in the core. Its ordinary width can only reduce the required search range. The test need not detect all favorable instances. The corresponding upper bound R from blocks can grow even if the smallest true cycle conflict budget stays constant. The polynomial runtime of the automatic full procedure refers to its **computed** R. A separate promised bound can yield a smaller search in the full graph without block filtering, using the same argument, but the code never trusts an unverified bound.

**Stress case found in internal review.** Use an all-blue diagonal and contract it. Take u→v blue, v→u red, plus t disjoint directed triangles xᵢ→yᵢ→zᵢ→xᵢ colored blue, red, red. Add u→x₁ red, yᵢ→xᵢ₊₁ blue and yₜ→v blue. Relative to the diagonal the only odd cycle gain is 1 on u,v. It costs just one unit of conflict with the maximum using the triangles and the two-cycle. The underlying graph is one biconnected block with an odd gain, hence the automatic upper bound at d=2 is 2t+1. Naively exploring the full core by pinning a private red edge on each selected triangle visits exponentially many states. The code first combines the disjoint gains of the two anchors. This covers every integer in this example and bypasses that search. The gap between true and computed parameters remains in general.

## Lifting to the target

After trimming the cheapest witness Y, omit from P the cycles meeting the retained flips. Flipping any subset of the others together with Y is valid. These cycles have total gain S ≥ W−U and at least H−1 of them have gain d by (1).

Reserve all gain-d cycles. Repeatedly choose d of the remaining cycles when possible. Two of their d+1 prefix sums coincide modulo d. Remove the intervening nonempty packet. Its gain is a positive multiple of d and is at most dH. The unused remainder weighs at most (d−1)H and is zero if all P gains are d.

In units of d the reserved cycles fill an interval from zero through at least H−1. Adding one packet of weight at most H preserves an integer interval starting at zero. This is also true at H = 1 when no reserve is needed. Thus every multiple of d up to S minus the remainder is possible. If the target t is congruent to y, y ≤ t ≤ b−V, then t−y is nonnegative and at most W−V. It is one of these multiples. The implementation uses subset-sum directly on the unaffected cycles, so often obtains more witnesses.

## Search, complexity and safe exits

For a cost within h of a minimum, the edge-forcing argument of [El Maalouly, Haslebacher, Taubner and Wulf, ESA 2025](https://arxiv.org/pdf/2506.22619#page=8) suffices. In a subproblem where the desired matching is not cheapest, it either uses an edge absent from all optima, or crosses an odd cut tight on the optimal face at least three times. Otherwise it lies on every defining tight constraint of that face, a contradiction. Requiring that edge or any two target edges of that cut strictly increases the optimum. In the bipartite case a single edge suffices. Repeating after removing endpoints gives depth at most h, also for maximization with costs reversed. Repeated-color duplicates can be merged.

[reserve.py](reserve.py) enumerates all one- or two-edge choices with strictly improving objective, collecting one witness per cost. At low depth it searches only in the core. A missing residue can be rejected globally if this search reached min(U, core width). Even with less depth, every target no larger than the searched ceiling would project to a witness costing no more than the target. Its absence below that ceiling proves infeasibility. No value is ruled out merely because some interpolation missed. The upper search, when needed, is on the full graph.

For a full run with (1), the overall time with m edges is at most (m+1) raised to 2 max(U,V) plus an absolute constant in the exponent. All bounds concern red/blue counts. If (1) fails, a full upper search can reach the entire width. The default depth cap returns unresolved counts explicitly. The solver never needs to trust the promise. With a cap, the upper and lower exclusion arguments and actual witnesses remain valid.

## A family separating the promises

See the function `petals(t,d)` for t,d ≥ 3. In a contracted bipartite graph give each position a blue diagonal. There are t markers around a ring. Each has a private all-red cycle of length d. From each marker to the next choose a direct blue arc or an all-red path of length d with private interior. At the first marker add a private two-cycle of gain 1. The contraction is strongly connected. Every non-diagonal edge lies on a directed cycle. The two shores each have t(2d−1)+1 vertices.

A nontrivial cycle is a private cycle or an entire lap. A lap meets every marker. Thus the exact spectrum is

    {di : 0 ≤ i ≤ t} ∪ {di+1 : 0 ≤ i < t}.

Take A to be the diagonals and B all the local d-cycles. The only active block is the gain-1 attachment. On each other block the modular potentials exist by propagating along paths of net length zero modulo d. We have f=t, R=d, K=1 and H=1, so (1) holds. The core has width 1. Keeping all compatible local flips from either core witness already fills the spectrum.

There are exactly two minima (diagonals and blue lap) and two maxima (local cycles and red lap). Diagonals versus red lap differ on one cycle of gain dt. Blue lap versus local cycles also differ on one cycle: each local detour joins the next marker in the symmetric difference, visiting every marker before returning. Thus **every choice of either extremum** has an unbounded comparison against some other matching as t grows. This separates the promise from the two-end bounded-gain hypothesis. It does not establish a separation from every previous Exact Matching algorithm. A general solver is free to exploit the visible block structure directly.

## Adaptive version with one modular query

Suppose a subroutine can rule out a residue, or produce **any** matching having it. It need not minimize cost, certify deletion bounds or find an independent set of adjustable cycles. Given a target k in the ordinary range, ask once for k modulo d. First try interpolation between A and B, so the query may also be avoided.

* On failure of the residue query, reject. The subroutine must distinguish actual failure from a timeout or an inconclusive trial.
* Given a witness, drop zero-sum packets of its A-flips as above. The resulting cost y ≤ a+U need not be the minimum in its class. Try the remaining disjoint switches from P.
* If the target was not reached and k < y, search from the bottom to k, a distance less than U. If k ≥ y, search from the top to k. Under (1), interpolation would have succeeded if k ≤ b−V. So the top search has distance strictly less than V. The program can simply measure those actual distances. It need not compute the true conflict parameters.

This gives an adaptive reduction to **one residue witness plus ordinary endpoint searches**. With no depth cap it is correct even outside the promise, though the exponent can then grow. Within the promise it is polynomial for fixed d, R and H given a polynomial residue subroutine, **even when the block estimate is large**. At d = 2 on general graphs a polynomial correct-parity witness procedure exists by [El Maalouly, Steiner and Wulf, Theorem 19](https://drops.dagstuhl.de/storage/00lipics/lipics-vol283-isaac2023/LIPIcs.ISAAC.2023.28/LIPIcs.ISAAC.2023.28.pdf#page=14). The residue statement makes no assumption of a cheapest parity oracle on general graphs.

[adaptive.py](adaptive.py) uses a callback. The [integration test](upstream.py) supplies the [bipartite fixed-group code](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/fixed_group.py). Its polynomial bound relies on an unreviewed structural proof. The interface does not verify a negative reply on arbitrary input. The integration tests compare all replies with known spectra. The default [bridge](bridge.py) uses no such callback.

### A stress test for the adaptive version

In `chain(t,d)` take the same stress example as in the block discussion, with the following lengths. There are t local cycles of length d+1 with first arc blue and remaining d arcs red. The two-cycle u→v→u gains one. A bypass from u enters the first local cycle through d−1 red arcs, traverses the first blue arc of each local cycle and goes on blue arcs to the next one or v, returning on v→u. Its gain is d. These are all the simple directed cycles, since continuing around a local cycle would return to its entrance. For the diagonal A and maximum B consisting of all local cycles and the two-cycle, the true R is one and K is zero. The whole graph after contraction is one bad block. Its R estimate is dt+1. For this example the raw A/B interpolation already yields each feasible target, but leaves many impossible targets without a negative certificate. One missing-residue query rules those out without a near-end search.

The petal example tests the positive branch. With t = 5 and d = 3 the bare comparison A △ B produces only multiples of three. The upstream solver on the pinned revision returned count 1 for residue 1 in the recorded run. Trimming and adding compatible local cycles recovers 4, 7, 10 and 13. Different valid witnesses can change which target is answered directly.
