# One modulus can find what all smaller red-count moduli miss

**Internal candidate lemma, not a priority claim.** This note builds on the [stage ring in the source project](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/negative-cover.md#2-a-ring-of-choices) and on [NickGuAI's pinned-extrema question and construction](https://github.com/NickGuAI/deterministic-exact-matching/blob/8d959bfed8ed1531edefcb7fa4448e12737ad4f9/research/counts/stress.md). Their lower bound already covers recombination of ordinary pinned extrema. The variation below asks about **congruence-constrained extrema** and uses a unique target. It does not retain their three-gain promise or extendibility. The candidate in [R5, question 2](ideas/R5.md) motivated the test.

## Statement

Fix an odd integer k ≥ 3 and an integer q ≥ 2. Put s = (k+1)/2. There is a simple connected bipartite red/blue graph with

    n = kq − 1 + s(kq + 1) + kq

vertices on each shore, a distinguished matching M and target x = kq − 1. Write w for red count. The following hold.

1. M is the **unique** cheapest matching subject to w ≡ x mod q, and in particular the only matching of count x. Making M an ordinary minimum by requiring its own edges takes exactly s pins. This refutes a bounded-pin conjecture already at fixed q = 2.
2. Write B(h,1) = 2h, and B(h,m) = 2h + m for m ≥ 2. Consider any perfect matching H minimizing or maximizing w subject to h edge decisions (require or forbid) and an arbitrary single constraint w ≡ r mod m, with m ≥ 1 coprime to q. Allow arbitrary ties. Among k specific edges of M, H contains at most **B(h,m)**. The decisions need not be consistent with M, only with H.
3. Therefore even recombining edges of a collection of such optima cannot yield the target if the sum of their budgets B(h,m) is below k. For q prime this covers all 1 ≤ m < q. For fixed q the required total budget grows at least as the square root of n. For m = 1 the bound becomes 2h, even allowing forbidden edges. For q = 2 an opposite-parity optimum recovers the target directly. For q odd, even the four unpinned parity extrema together miss it.

This concerns the red count alone. There is no claim about arbitrary modular tags, adaptive graph transformations, weighted objectives unrelated to w, or algorithms allowed to build witnesses using edges outside the union.

## Graph

Represent row i and column i by one position and use all diagonal edges for M. Each directed alternative i → j is the edge from row i to column j. Off-diagonal choices of any perfect matching form disjoint directed cycles.

There are k cyclic stages, numbered from zero. In stage i prepare one long route of q − [i=0] positions and s short routes of q + [i=0] positions each. The names refer to the two roles in the source construction. Connect consecutive positions on each route, and connect every end of a route to every start in the next stage. Long positions have red diagonals and blue departures. Short positions have blue diagonals and red departures. The first long position of each stage is a marker. The k edges counted in the bound are their diagonals.

Attach to each marker a private directed cycle through q fresh positions and back to that marker. The new diagonals are blue. Every arc in this cycle, including the new departure at the marker, is red. Selecting the cycle in place of the diagonals therefore adds q. Call this a bonus. All alternatives are on directed cycles, and no two alternatives share the same ordered pair. See [construction](barrier.py).

## Counting

A bonus, if entered at all, must be used in full. The same holds for routes on the ring. Each stage has the same number t of selected routes by conservation. Any equally sized selections can be joined by bijections between consecutive stages. Let j be the total number of selected long routes and z the number of bonuses. Then

    w(H) − x = q(tk − 2j + z) + t.

The t term comes from the length adjustment on stage zero, independent of which routes are used. At t = 0 the difference is qz. At t ≥ 2 it is strictly positive because j ≤ k. At t = 1 it is 1 modulo q, so cannot be zero or improve M in its own class. At t = z = 0 we have precisely M.

Fewer than s required diagonals cannot stop a negative one-lap switch. Use the long route wherever not blocked, and elsewhere choose any unblocked short one. At least s long routes survive. With no bonus the gain is at most 1 − q < 0. Requiring s marker diagonals leaves j ≤ s−1, so every nonempty traversal or bonus has positive gain.

## Recombination bound

The following strengthening of our initial bound came from a separate Codex proof check. A **free** stage for a route swap has no endpoint of any decision, including its bonus. There are at least k − 2h free stages.

- For a maximum, a selected marker diagonal leaves its private bonus entirely unused. If m such bonuses are available, add them at once, improving by mq. Each decision interferes with at most one such local replacement. Hence at most h + m − 1 marker diagonals occur.
- For a minimum with t ≥ 1, any free stage with its marker diagonal must use a short route. Swap that route to long in m/gcd(m,2) such stages. Changes can be simultaneous because transitions are complete between adjacent stages. Redirect both ends when two changed stages meet. The cost drops by 2q per swap and the total drop is divisible by m. Thus at most 2h + m/gcd(m,2) − 1 markers occur.

### A minimum with t = 0

There is nothing to prove if k ≤ B(h,m). Otherwise h < s. We show that a matching consisting of diagonals and bonuses cannot be a minimum in its residue class.

Each within-stage decision designates its own stage. Each cross-stage decision must forbid an arc because t = 0. Designate its tail stage and block its tail. At a designated stage preserve the existing bonus status. Block any required diagonal position and the tail of any forbidden within-route arc. Each decision blocks at most one short route. Since s > h we can go around once using one unblocked short in each of the p ≤ h designated stages. Use the long route elsewhere and remove the b bonuses previously chosen in the undesignated stages. Any forbidden diagonal was already absent because of a bonus and stays absent. A required off-diagonal arc necessarily belonged to a preserved bonus. No forbidden transition out of a designated stage can be used. Relative to the initial matching the change is

    1 − q(k − 2p + b).

This is strictly negative, which suffices at m = 1. For m ≥ 2 let a be the inverse of q in {1,…,m−1} modulo m. Because k > 2h + m and b ≤ k − p,

    2 ≤ c = k − 2p + b − a ≤ 2(k − p).

Write c as a sum of at most k − p twos and threes (for odd c take one three). At separate undesignated stages, switch long to short for an increase of 2q or also add the bonus for an increase of 3q. No cross-stage requirement exists and all forbidden transition tails were avoided. The final change is 1 − qa, strictly negative and divisible by m. This contradicts optimality.

### Equality and union

For odd m ≥ 3 take q ≡ −1 modulo m, k = 2h + m, and force h marker diagonals. At t = 1 let d be the number of shorts beyond the h required short stages. There can be at most d bonuses, so z ≤ d. The difference is 1 + q(2d + z − m). To stay congruent to M we need 2d + z ≡ 1 modulo m. It cannot equal 1, hence is at least m + 1. Other t cannot improve either. M attains B(h,m) markers in this case.

For any family of the stipulated optima the number of markers in the union is at most the sum of the corresponding B bounds. Missing one marker excludes M and therefore every solution of weight x. In particular, for q odd and h = 0 the t = 0 proof excludes both parity minima, and the swap argument gives zero markers for both minima. Each parity maximum has at most one marker and the one in the unrestricted maximum's class has zero. Together the four matching witnesses cover at most one marker. For this graph the gcd of cost differences is one since q and 1−qk occur as changes. Thus the normalized parity calculation of [parity.py](parity.py) uses ordinary parity here.

## Scope of the tests

[barrier.py](barrier.py) enumerates all 861 matchings for each of (k,q) = (3,2),(3,3), checks the counting formula and both extrema for every feasible single required or prohibited edge and red-count residue with m ≤ q coprime to q. It also compares marker counts for 120 parameter pairs without decisions via the formula and tests 52,030 one-lap choices in the equality family. These are finite checks, not a general proof or an independent external review.
