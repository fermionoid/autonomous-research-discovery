# From a residue to an exact matching · 从模约束回到精确匹配

[English](#english) · [中文](#中文) · [Verification](verification.md)

## English

This research application tests whether a modular matching witness can be corrected to the desired **integer** number of red edges. The general problem remains open in this work. No external review or priority claim is implied.

- **Start with [the reserve argument](reserve.md).** Compute two extrema and keep their disjoint alternating cycles. Use one modular witness to correct the residue. In an explicit parameter regime, unaffected cycles fill the remaining distance except near the endpoints. [adaptive.py](adaptive.py) implements this reduction. A separate [block test](reserve.py) can certify sufficient conditions without a group oracle.
- **See [a limitation of pins](pinning.md).** On a family of simple bipartite graphs a unique residue minimum may require arbitrarily many pins to become an ordinary minimum. Even extrema under smaller coprime red-count moduli miss necessary edges under an explicit budget.
- **Compare [the two endpoint arguments](arithmetic.md).** The agents recovered a method already in the upstream repository. A refined projection threshold and a parity probe add testable predictions. The code can return unknown.
- **Review the [two prompts](ideas/input.md) and [EM-04 check](em04/README.md).** The full downstream proofs include additional work by the integrating Codex session. In particular the reserve algorithm and modified ring are not claims that a single agent produced the entire result unaided.

The project draws on [Fermi's public Exact Matching research](https://github.com/fermionoid/deterministic-exact-matching/tree/437bec55d3589f12e4ea5d81da67498deda4eb65), [Chao Xu's observation](https://github.com/fermionoid/deterministic-exact-matching/issues/3#issuecomment-7792668250) and [NickGuAI's recombination question](https://github.com/fermionoid/deterministic-exact-matching/pull/1). The method accounts for the gap between fixed moduli and integer targets. It does not require the full Strict Δ candidate theorem.

### Try it

With Python 3.13 and NetworkX 3.6.1, set EM to a trusted local checkout of the public project. From this directory run

~~~sh
python3 -B bridge.py "$EM/cases/square.json"
python3 -B reserve.py
PYTHONPATH="$EM/research" python3 -B upstream.py
python3 -B -m unittest test_transfer
~~~

[bridge.py](bridge.py) accepts the same n, r, edges JSON format and zero-based witness indices as the [existing solver](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/decision.py). It tries parity on bipartite inputs, then a capped search using d = 2 and 3. Pass an existing exact solver explicitly as a fallback only if an exponential worst case is acceptable.

~~~python
import bridge, decision
answer = bridge.solve(instance, depth=1, fallback=decision.solve)
~~~

## 中文

这次把两种研究策略用回 Exact Matching。核心问题是拿到“模 d 正确”的匹配后，能否补成红边数恰好等于 k 的匹配。

**最值得复核的是[保留交替环的归约](reserve.md)。** 先用少量互不相交的环调好余数，再利用极值匹配之间尚未被占用的环补足整数差。若调余数会占用太多环，就不能保证补齐。程序给出一套图上可检查的充分条件，也提供直接调用原仓库固定群求解器的测试。

另一个结果是[固定边策略的反例](pinning.md)。即使目标是某个模数下唯一的最低成本匹配，也可能需要固定随规模增长的边数才能让它成为普通最低成本匹配。它说明一种证明路线有局限，没有推翻一般算法的可能性。

[三种组合在 EM-04 上的对照](em04/README.md) 以及[六边形投影判据](em04/visibility.md)另列。

[验证记录](verification.md) 区分穷举、抽样、局部 Lean 核验和未验证的全局步骤。默认程序保留 unknown，不把找不到见证当成无解。上游 Exact Matching 仓库未改动。
