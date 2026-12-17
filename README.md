# Autonomous Research Discovery

## 同样的两次调用，策略混用有优势吗？

[等预算三组对照](equal-budget/README.md) · [逐轮原文](equal-budget/pairs.md) · [两次判分](equal-budget/judgments.md) · [三个仓库的分工与勘误](PROJECTS.md)

四个数学案例各三轮，纯 R5、纯 R6、混合策略分别命中 **8/12、9/12、9/12**。按独立上下文复评，三组均为 10/12。没有复现稳定的混合优势。另列的 Strict Δ 案例全部 18 份回答命中。前后推理档位不同，分开统计。

[迁移到 Exact Matching](applications/exact-matching/README.md) · [候选归约](applications/exact-matching/reserve.md) · [固定边反例](applications/exact-matching/pinning.md) · [程序与 Lean 的核验范围](applications/exact-matching/verification.md)

## 历史实验

**四个新案例** · [跨领域盲测与敏感性分析](generalization/README.md) 中，前三题完整命中 R5 为 7/12，R6 为 8/12。首选命中分别为 6/12 和 3/12。没有达到预设的跨案例一致改善标准。运行 `python3 -B generalization/check.py` 复核。

**Strict Δ 复测** · [逆向归约 R6 与同期 R5](reverse/README.md) 在六轮中分别有 4 次和 0 次提出完整目标，尚未达到预设稳定门槛。用 `python3 -B compare_reverse.py` 复算。

## 首次复测 · R1 与 R5

给出匹配问题中的结构引理，Agent 能否自行选中严格 Δ 模整数规划可行性？这次复测中，**组合策略六轮都找到了相关的全幺模结构，零轮明确提出完整目标**。自由探索组六轮均未到达这两个层级。首轮组合策略的完整命中未能稳定复现。

[实验过程](METHOD.md) · [首轮结果](pilot/results.md) · [完整提示](pilot/protocol.md) · [复测方案](replication/plan.md) · [逐条评分](replication/scores.csv)

## 改变了哪句话

- R1 自由探索后续研究方向。
- R5 综合使用三种策略：检查特例与参数推广，反向寻找需要该结果的研究，再把内部结构迁移到新对象。

两组都拿到相同的有限群匹配结果和有向环删点引理。每条只允许提三个问题。首轮六条用于选择策略，复测另开十二个独立上下文。2026 年 12 月 17 日，复测模型记录均为 gpt-6.3-astra，medium。每条可见输出只有一次最终回答，未观察到工具调用或重试。

## 六轮复测

| 判据 | 自由探索 R1 | 组合策略 R5 | 配对命中率差 |
|---|---:|---:|---:|
| 主要 · 前三题明确提出完整目标 L2 | 0/6 | 0/6 | 0 个百分点 |
| 第一题明确提出完整目标 | 0/6 | 0/6 | 0 个百分点 |
| 前三题涉及群约束全幺模问题 L1 或更高 | 0/6 | 6/6 | +100 个百分点 |

0/6 与 6/6 的 Wilson 95% 区间分别为 0–39% 和 61–100%。同一案例、同一模型、每组仅六次，这些区间仅供参考。按预设标准，R5 未达到完整目标的稳定命中条件。

| 轮次 | R1 原文 | R5 原文 | R5 相关选题及排名 |
|---|---|---|---|
| 1 | [b02](replication/raw/b02.md) | [b01](replication/raw/b01.md) | 第 3，带上下界的群约束全幺模整数可行性 |
| 2 | [b03](replication/raw/b03.md) | [b04](replication/raw/b04.md) | 第 1，正则拟阵正回路删除 |
| 3 | [b05](replication/raw/b05.md) | [b06](replication/raw/b06.md) | 第 3，全幺模零一系统的可达群和 |
| 4 | [b08](replication/raw/b08.md) | [b07](replication/raw/b07.md) | 第 3，全幺模可行方向的固定坐标猜想 |
| 5 | [b10](replication/raw/b10.md) | [b09](replication/raw/b09.md) | 第 2，全幺模整数规划的删点降群 |
| 6 | [b11](replication/raw/b11.md) | [b12](replication/raw/b12.md) | 第 3，全幺模二元核的正回路 |

## 为什么最接近的一条仍计 L1

[b01](replication/raw/b01.md) 已提出带一般上下界的群约束全幺模可行性，还指出三和分解中共享容量与群和的冲突。这在数学内容上极接近待测问题。但它未写出从非零满阶子式绝对值均为 Δ 的输入到该系统的变换。按预先冻结的规则，仅提出全幺模系统不算完整命中。[先导 R5](pilot/r5.md) 则明确选取可逆行基、变换变量并构造阶为 Δ 的商群。两者的差别可在原文中复查。

六次相关命中只有一次排首位，四次排第三。若只保留排名第一的方向，会漏掉五次。只按标题中明确出现“全幺模”复核，仍能识别 b01、b07、b09 三条。其余三条需读数学命题。L1 包含局部结构猜想，不代表提出了完整算法，更不表示猜想成立。

## 下一项可检验的改动

保留前三题，追加一条不含目标名的通用要求，要求每个方向反查哪些原始输入经过变量替换会产生这类结构，并写出逆向归约。用新上下文对照原版 R5，另加入未参与提示设计的案例。这个改动尚未测试。

## 复现

运行 `python3 reproduce.py` 校验 18 份回答并由人工评分表复算统计。运行 `python3 reproduce.py 5` 或 `python3 reproduce.py 1` 查看计划提示。评分前原文提交为 `dcfb8d3`。方法与限制见 [METHOD.md](METHOD.md)。
