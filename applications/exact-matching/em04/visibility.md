# What a complete list of red counts can reveal about the hexagon

**Internal derivation.** Inspired by [f05](f05.md), [f06](f06.md) and the [repository hexagon lemma](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/hexagon.md). Assume the latter's description. This concerns the information in a scalar spectrum without witnesses or further edge queries.

Fix a,b with 0 < a < b, b ≠ 2a. Put α = a/gcd(a,b), β = b/gcd(a,b), m = α+β, s = U−V. The integer points satisfy

    0 ≤ x ≤ U,   0 ≤ y ≤ V,   L ≤ x−y ≤ H.

The bounds are canonical: −V ≤ L ≤ min(0,s) ≤ max(0,s) ≤ H ≤ U. Subtract the minimum weight and divide by gcd(a,b), so the scalar spectrum consists of αx+βy. Compare two intervals for the **same U,V**.

**Criterion.** The spectra agree if and only if the two intervals are identical or both contain at least m integers and have the same pair of clipped bounds

    (max(L, min(1−α, s+1−β)), min(H, max(β−1, s+α−1))).

*Proof.* Every diagonal d = x−y from L to H occurs. Its scalar residue is αd modulo m, and α is invertible. A non-full cyclic interval of residues determines the unique integer interval containing zero with that image after multiplying by the inverse. Thus a short interval can only agree with itself.

If H is lowered and the clipped right endpoint changes, put d equal to one more than the smaller H. Then d ≥ max(0,s), and d < β or d < s+α. In the first case (d,0) is alone in its scalar fiber of the rectangle. In the second case (U,U−d) is alone. Indeed the primitive upward step is (β,−α), and the downward step is (−β,α). Neither is possible at the relevant endpoint. The larger interval therefore contributes a new scalar. Exchange the axes, including α and β, for the left endpoint.

Conversely suppose both intervals contain at least m integers and the clipped bounds agree. Take a point from the first interval above the second interval's H'. While d > H', we have d ≥ β and d ≥ s+α, hence x ≥ β and y ≤ V−α. Take the downward step, preserving the scalar. At the first entry d ≤ H', we still have d ≥ H'+1−m ≥ L'. Mirror the argument for points below L'. This proves inclusion, and symmetry proves equality.

**Realizability.** Every such hexagon is realized by a product of independent two-terminal choices. Take z = min(U−H,V+L), p = V+L−z and q = U−H−z. Use H−p copies of {0,a}, −L−q copies of {0,b}, z copies of {0,a+b}, p copies of {0,a,a+b}, and q copies of {0,b,a+b}. Multiplicities are nonnegative by L ≤ s ≤ H. Adding the coordinate maxima and extremes of x−y gives U,V,L,H. Each gadget uses parallel choices, so its gains meet the promise and the hexagon lemma applies. To make a simple red/blue graph replace each choice of positive weight w by its own path of length 2w+1 between the terminals with w odd positions red and all other edges blue. A zero choice is a direct blue edge. In a perfect matching exactly one path uses its odd positions. Switching that choice changes a single alternating cycle. Costs and all gains are preserved. For comparisons of two different constructions pad the smaller with forced blue pairs if the order must agree.

**Loss of information.** Set U=V=m and L=0. Compare m copies of {0,a,a+b} to m−1 such copies and one {0,a+b}. Their H values are m and m−1. The only lost point (m,0) has the same cost as (α,α). Even an exact oracle for all red counts on that single instance cannot distinguish these two H values from those data. This does not rule out recomputation on restricted faces or algorithms using the graph itself.

### Numerical check and scope

Run `python3 -B visibility.py`. For 0 ≤ U,V ≤ 10, 1 ≤ α < β ≤ 8 coprime with β ≠ 2α, this compares the predicted equivalence classes to the explicit sets of scalar values in both directions. The gadget enumeration independently sums their coordinate choices. It checks 2,926 hexagons, 58,520 labelled spectra, and 20,316 descriptions redundant within their fixed rectangle and weights. These counts are arithmetic checks, not independent graph instances or a test of polynomial solvability.

For a small example take a = 1, b = 3, m = 4. Replacing one {0,1,4} gadget among four by {0,4} removes (4,0) without removing scalar weight 4. The scalar membership query for 4 now has to use (1,1) instead. Querying on restricted graphs or obtaining a particular witness can carry more information than the original scalar set.

### Formal arithmetic statement

[Visibility.lean](Visibility.lean) proves the entire equivalence for two given filled integer hexagons with the same rectangle. It assumes positive normalized coefficients and a Bézout identity, derives the primitive fiber step, and proves the forward and reverse implications. The necessity proof checks the first extra diagonal directly. If it can move down to the other band at all, that band already has at least m diagonals. The proof does not formalize the graph-to-hexagon theorem, graph gadget realization, or a general Exact Matching algorithm.

Run `lean -j1 -DwarningAsError=true Visibility.lean` with Lean 4.37.0. The reported dependencies of `Visibility.criterion` were propext, Classical.choice and Quot.sound.
