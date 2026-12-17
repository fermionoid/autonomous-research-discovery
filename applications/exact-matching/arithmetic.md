# A sharp interior cutoff and a one-sided parity test

These are candidate arguments. The [source draft](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/bounded-change.md) already gives polynomial time under the two-extreme assumption for fixed D. The [R5 response](ideas/R5.md) recovered its first argument. The [R6 response](ideas/R6.md) suggested the following refinement. No priority claim is made.

## Projecting a modular answer back to an integer

Let A, B be a minimum and maximum perfect matching of an undirected red/blue graph, with costs a and b. Assume that each alternating cycle at **either of these two specific anchors** changes the count in absolute value by at most D, an integer ≥ 1. Put L = lcm(1,…,D), C = (D−1)(D−2). Then for

    a+C ≤ k ≤ b−C

the target k is attainable exactly when some perfect matching has count congruent to k modulo L. A congruent witness suffices for construction. The modulus can be large. This is not a polynomial-time algorithm for unbounded D.

**Arithmetic claim.** Take a list of positive integers at most D, of total S. If t ≥ C and S−t is a positive multiple of L, some sublist totals t.

For D = 1 use ones. For D = 2 remove twos and pairs of ones to delete exactly S−t. Otherwise either some v < D appears at least D−1 times, or D appears at least D−2 times. Without this,

    S ≤ (D−2)D(D+1)/2 − D < L+C.

The left bound and L+C for D from 3 to 9 are (3,8), (16,18), (40,72), (78,80), (133,450), (208,882), (306,2576). For D ≥ 10, L ≥ 2^(D−1) ≥ D³/2. For the first inequality each D·binom(D−1,j) divides L: for a prime power p^e, the factorial valuation contribution at this level is floor(D/p^e) minus floor(j/p^e) minus floor((D−1−j)/p^e). This is zero or one and vanishes above D. The largest binomial coefficient is at least the average. The exponential bound over the cubic follows by induction from D = 10.

Reserve all copies of this v and let H equal D for v < D, D−1 otherwise. There are at least H−1 reserved copies. Until fewer than v other entries remain, use a repeated prefix residue among the first v+1 partial sums to remove a nonempty packet of weight divisible by v and at most vH. Let r be the remaining weight. We have r ≤ (v−1)H and r ≡ t mod v because v divides L. If r > t, then

    t ≤ (v−1)H − v ≤ C−1,

a contradiction. Keep the remainder. The deficit is now a multiple of v. Measured in units of v the reserved copies reach 0 through at least H−1, and each packet extends this integer interval because its size is at most H. Thus the deficit can be filled. The constructive version in [projection.py](projection.py) adds packets until the deficit fits the reserve.

For a witness above k, decompose its difference from A into disjoint alternating cycles. Each increment from A is nonnegative by minimality and at most D by hypothesis. Ignore zeros, set t = k−a and apply the claim. If the witness is below k, start from B and use losses with t = b−k. The graph need not be bipartite. The Python adapter implements bipartite row witnesses.

**Boundary and period.** For D ≥ 3, C−1 = D(D−1)−D−(D−1) cannot be a nonnegative combination of D and D−1. Modulo D the coefficient of D−1 would have to be at least D−1. But C−1+L is representable: the same coefficient D−1 works because L ≥ D. Use enough disjoint red/blue alternating cycles of gains D and D−1 to realize this witness far from the upper end. This rules out a smaller nonnegative uniform lower cutoff. Complement colors for the upper cutoff. If a universal modulus P is to work away from both ends, disjoint copies of a single gain d ≤ D require d to divide P. Otherwise choose a large attainable multiple of d and shift it by P inside a sufficiently long range.

The threshold improvement concerns the implication from modular witnesses. Without such an oracle, the first C+L values from the lower end contain a witness of every attainable residue, by repeatedly projecting down. This still involves L. The previous search already treated fixed D.

## A one-sided check using normalized parity

In a bipartite board with at least two distinct costs, let g be the gcd of all cost differences. Normalize by subtracting a and dividing by g. Compute the minimum and maximum in each of the two normalized parity classes. A missing opposite parity would contradict the definition of g. The same-cost case is separate.

**Claim.** Suppose that every cycle at a chosen minimum A has gain 0, g or 2g. For each parity, the maximum witness Bᵣ in that parity and A suffice to recover every cost in that parity from a up to w(Bᵣ). Indeed their normalized increments are zeros, ones and twos. Pair the ones, leaving a single one if the parity is odd. Selecting the singleton when present and as many twos or pairs as necessary yields each such target. It suffices that this gain check pass on the two observed comparisons. An analogous argument holds with signs reversed.

The independent agents both described the following warning. In [single_end(t)](examples.py), flipping any subset of the t red two-cycles gives 0,2,…,2t. The global cycle of gain one blocks every two-cycle. These are all possibilities, because entering a pendant vertex forces immediate return. A minimum alone sees only gains 1 and 2, but odd targets above 1 are absent. Computing the **maximum per parity** handles this example.

### Computing the four anchors

This uses the classical bipartite correct-parity optimization idea, see [El Maalouly, Steiner and Wulf](https://drops.dagstuhl.de/storage/00lipics/lipics-vol283-isaac2023/LIPIcs.ISAAC.2023.28/LIPIcs.ISAAC.2023.28.pdf) and the discussion of BCPM in [ESA 2025](https://arxiv.org/pdf/2506.22619). Here the modulus is applied after normalization.

1. [parity.py](parity.py) uses assignment optimization in each direction. Relative to an optimum, direct the alternative in row i to the current owner of the new column. Its loss is the cost increase at the minimum, decrease at the maximum. All cycles have nonnegative total loss. Ignore intercomponent arcs because they cannot belong to any cycle.
2. In each strongly connected component take shortest-path distances h from a root. For arc i→j of loss c, the reduced loss c+h(i)−h(j) is nonnegative. Its value is a difference of closed-walk costs, by appending the same return path to the two paths to j. Thus it is a multiple of g. Conversely, every matching difference is a signed sum of cycle losses, and reduced losses telescope. The gcd of all reduced losses is exactly g. If zero, all costs agree.
3. Divide by g. In the double cover a traversal adds its normalized cost modulo two to the layer. Find the cheapest walk from a vertex in layer zero to its copy in layer one over **all** starting vertices. Break ties by shortest length. Any repeated base vertex other than the endpoints would split the walk into shorter closed walks, one of which is odd and no more expensive. Hence the winner projects to a simple cycle. Every matching of opposite parity contains at least one such odd change, and all changes cost nonnegative loss. This gives the optimum opposite-parity witness.
4. For each of the at most six pairs of distinct extrema, run an integer subset-sum table on their independent cycle changes. This also tolerates signed changes. Validate membership using witnesses. Integers outside the normalized parity ranges are impossible. Values inside but not reconstructed return **unknown**.

For n rows and m choices the dense assignment and distance passes cost O(n³). The double cover uses O(n) shortest-path calls with nonnegative lengths, O(n(m+n) log(2+n)) time after equal-color deduplication. The subset-sum range has at most n+1 entries and all returned witnesses use O(n²) storage. No general-graph parity optimization is assumed.

### Why more than one method matters

The [bonus ring](pinning.md) supplies examples where even the four parity anchors miss the only exact witness. The [one-anchor reserve test](reserve.md) has a different sufficient condition. Neither is a full solver for general Exact Matching.
