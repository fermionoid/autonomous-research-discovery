# 三个仓库的分工与复核顺序

2026 年 12 月 17 日。固定复盘所用的数学版本，研究实验与数学稿件分开存放。

| 仓库 | 当前可用的内容 | 优先复核事项 |
|---|---|---|
| [Deterministic Exact Matching · 公开](https://github.com/fermionoid/deterministic-exact-matching/tree/437bec55d3589f12e4ea5d81da67498deda4eb65) | 原始问题、26 条核查任务、固定群求解器、结构引理、极值与反例 | 原问题要求红边数恰为 k。先用单个模见证做整数修正，明确何时返回 unknown。|
| [Strict Δ · 公开](https://github.com/fermionoid/strict-delta-modular-ip/tree/c14a46281e73ab0b9b817b1362a4d53a90bbf1ab) | 固定 Δ 下严格模整数可行性与见证构造的候选稿 | 先核对删点定理、三端口拼接和恢复，再判断复杂度。没有覆盖一般线性优化。|
| [Autonomous Research Discovery · 公开](README.md) | 选题策略、盲测、[可执行迁移实验](applications/exact-matching/README.md) | 区分命中已知问题、提出可验证的新命题、证明命题三种成果。|

## 两次迁移做了什么

1. **从匹配到整数规划。** [公开的四阶应用](https://github.com/fermionoid/deterministic-exact-matching/blob/8279fe118815793fe453ee54fd022d58d3657adf/research/klein.md#L325) 在先。[许超指出的推广方向](https://github.com/fermionoid/deterministic-exact-matching/issues/3#issuecomment-7792668250) 促成了对任意固定 Δ 的独立重建。草稿借用有向环删点引理，把分解接口上的标签一起处理。完整结论仍待审查。
2. **从模约束回到精确整数目标。** [本次自适应程序](applications/exact-matching/adaptive.py) 最多问一次某个余数能否达到，再从同一个见证删去零和环组，利用不相交的极值交换补足整数差额。[可检查的充分条件](applications/exact-matching/reserve.md) 说明何时只需在端点附近搜索。程序没有把 Strict Δ 草稿当作已证定理，也没有把多个独立余数当作共同见证。
3. **从猜想回到反例。** [关于固定边的候选反例](applications/exact-matching/pinning.md) 将 [项目的负环构造](https://github.com/fermionoid/deterministic-exact-matching/blob/437bec55d3589f12e4ea5d81da67498deda4eb65/research/negative-cover.md) 与 [NickGuAI 的重组问题](https://github.com/fermionoid/deterministic-exact-matching/pull/1) 结合。即使给出较小模数下的极值匹配，重组也可能缺少必要边。这不能排除其他算法。

## Strict Δ 版本勘误

初始导入的 Git tree 与公开版子目录一致。公开稿及独立仓库初版 [§6](https://github.com/fermionoid/strict-delta-modular-ip/blob/c14a46281e73ab0b9b817b1362a4d53a90bbf1ab/tu-feasibility.md#L237-L243) 写出 t = 0，a = b = 1，u = s = 0。此时 a + 2b + s = 3。模 5 取到 4 的唯一见证是 **(a,b,t,u,s) = (0,2,0,0,0)**。t 为 1 时至多为 3，t 为 2 时为 1。这个例子已在[小测试](applications/exact-matching/test_transfer.py)中列为回归检查。独立仓库的 README 已标注勘误，初版正文和 PDF 保留原样。示例更正对主证明的可靠性不作担保。
