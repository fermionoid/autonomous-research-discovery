# EM-04 · Can two agents get past the same obstacle?

[Challenge](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/tasks/EM-04.md) · [Protocol](plan.md) · [Reference proof](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/hexagon.md) · [New diagnostic](visibility.md)

## English

All three pairs recovered the path-independent lift and the filled hexagon. None supplied deterministic polynomial-time optimization of both slanted bounds for variable a,b. This is a one-case transfer check, separate from the 90-answer experiment.

|Pair|What it recovered|What to check|
|---|---|---|
|R5 + R5, [f01](f01.md), [f02](f02.md)|Two cycle-packing queries and a zonotope proof of saturation|The headline of f01 overstates equivalence. The forward reduction is enough for that argument. Its final paragraph correctly disclaims the full reverse reduction.|
|R6 + R6, [f03](f03.md), [f04](f04.md)|A section-by-section hexagon proof and endpoint search with a growing exponent|The lower-profile proof in f03 uses independent flips. In f04 the bounded-depth argument begins at an extremum and counts progress on a pure axis. Neither is a uniform polynomial bound.|
|R5 + R6, [f05](f05.md), [f06](f06.md)|Packing and an explicit range in which a scalar query recovers a packing threshold|If the queried positive-axis coordinate is below b/gcd(a,b), the scalar has a unique nonnegative representation. Beyond that, collisions can hide the slanted boundary.|

All six used fresh contexts and the same output request. Two longer-running attempts, f02 and f03, received neutral requests to finish without further mathematical information. They were not resampled. Realized reasoning time was not matched. The pairs reproduced earlier internal arguments, so these are evidence about recovery and the bottleneck, not six new discoveries.

**Follow-up by the integrator.** The [scalar-spectrum criterion](visibility.md) characterizes when two canonical bands yield identical sets of red counts. [Lean](Visibility.lean) checks the arithmetic equivalence for filled hexagons. The [finite check](visibility.py) covers 58,520 labelled spectra. No claim of external validation or novelty. In particular this does not exclude additional queries on altered graphs.

## 中文

三种组合都恢复了已有的二维坐标提升和无孔六边形，也都没有解决两个斜向极值的统一多项式时间计算。混合组指出何时能用单个红边计数反查环打包阈值。沿着这条线，整合会话给出了[哪些斜边界无法从完整计数集合区分](visibility.md)的判据。Lean 只验证给定六边形之后的整数算术。该题没有计入主盲测的命中率。
