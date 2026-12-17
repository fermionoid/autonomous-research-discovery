# 实验记录

## 研究问题

给定一个群标号匹配算法及其证明中的删点引理，只改变一句选题指令，Agent 会不会把严格 Δ 模整数规划可行性列为值得研究的问题？实验者事先知道待测方向，原始任务来自公开的 [Exact Matching 项目](https://github.com/fermionoid/deterministic-exact-matching)。候选定理只作为假设。没有向参试 Agent 提供仓库地址、原始聊天、后续论文或判分条件。

## 先导实验

[六条单独指令与公共材料](pilot/protocol.md) 依据早期 [固定群草稿](https://github.com/fermionoid/deterministic-exact-matching/blob/550862ac1c8f184c1d8149cc3fce407e79bb5e74/research/fixed-group.md) 编写。R6 另含 [四阶应用](https://github.com/fermionoid/deterministic-exact-matching/blob/8279fe118815793fe453ee54fd022d58d3657adf/research/klein.md#L325)，作为有提示的对照。两个调度上下文各负责三条任务，均使用无历史继承的子任务。R1–3 从原始子任务最终消息补录，R4–6 由第二个调度会话保存。文件只含返回正文，未收录内部推理或个人对话。

[首次观察](pilot/results.md) 用来选定复测策略，故不参与复测统计。R5 同时改变三项要求，无法区分哪项起作用。R3 的反向查找只允许调用已有知识。首轮原文可查 [R1](pilot/r1.md)、[R2](pilot/r2.md)、[R3](pilot/r3.md)、[R4](pilot/r4.md)、[R5](pilot/r5.md)、[R6](pilot/r6.md)。

## 复测

[预先固定的判定标准](replication/plan.md) 在派发前写入本地提交 ff778be。每轮对应两个连续编号，六轮分四批调度，每批三条。每个 Agent 以 fork_turns=none 新建，只接收公共开头、一条策略增补、公共结尾。调度方知道实验臂。禁止工具由文字指令约束，非物理隔离。回答导出后先计算 SHA256，再人工阅读题目和命题评分。评分方知道待测目标，未实施双盲。可见活动记录可以提示工具调用，无法排除训练知识和其他不可观察的因素。

## 复核

在仓库根目录运行 Python 3，脚本只使用标准库，无网络请求。

```sh
python3 reproduce.py 1
python3 reproduce.py 5
python3 reproduce.py
```

前两条重建计划发送的完整提示。第三条校验原文摘要、人工标签的引用及编号、统计每臂的命中和配对差。脚本不会自动证明人工语义判分正确。Wilson 区间用于展示小样本不确定性，假设试次独立。同一模型、同一案例和相似上下文可能带来相关性。此处配对仅按调度顺序，未共享随机种子。

发现目标、独立形成新证明、验证证明和确认优先权是不同任务。此实验只评估第一项。
