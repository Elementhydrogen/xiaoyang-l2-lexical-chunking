# 更新日志 · Changelog
## 2026-12-23 · 分开比较综合强度和答对概率

- [逐词对照](docs/rt_scale.md)复核两批模拟的三期不限时成绩。固定默认名单和末次公式，单换任一种前史强度，D60 选快的概率平均收益转正，综合强度平均收益仍未转正。双换时两者均转正。
- 新增 `bash reproduce_all.sh --rt-scale`。在每词每条分支分别换算，再拆分强度增量差与换算斜率差，保持原调度。

### English

[Branch-level comparisons](docs/rt_scale.md) showed that a positive average gain in predicted accuracy could coexist with a negative average gain in the model's underlying strength score.
## 2026-12-23 · 分开检验识别和产出强度

- [两批词表的状态替换](docs/rt_traces.md)中，从默认前史出发，单换任一种强度都能使不限时 D60 的选快平均收益由负转正。两种替换都扩大结课损失。保留原调度。
- 新增 `bash reproduce_all.sh --rt-traces`，逐词检查其他状态、核对原生六项成绩及预期计费。

### English

[Recognition and production states](docs/rt_traces.md) each changed the sign of the average simulated day-60 advantage when swapped separately from the default history. Both swaps increased the immediate disadvantage.
## 2026-12-23 · 分开交换名单、前史状态和末次奖励

- [两批各 24 张模拟词表](docs/rt_exchange.md)中，固定名单和末次公式，只换前史状态，四种组合的不限时 D60 选快均差都由负转正。结课损失也更大，未改变调度。
- 新增 `bash reproduce_all.sh --rt-exchange`，逐表核对原生分支，检查名单转交、计费和未练词。

### English

[Crossing choices, training states and final rewards](docs/rt_exchange.md) isolated a reversal in the average return of selecting faster words. The earlier training state was sufficient to change its sign across all four fixed combinations in both batches.
## 2026-12-23 · 同一记忆状态，两种评分时限

- [独立词表复算](docs/rt_deadline.md)中，默认模型停练 30 天后的选快优势从限时 +0.227 变为不限时 −0.107 个百分点。无额外间隔奖励模型仍为正。保留原调度。
- 新增 `bash reproduce_all.sh --rt-deadline`，含同一状态配对读数、用时置换和原计分对照。

### English

[Changing only the scoring deadline](docs/rt_deadline.md) reversed the day-60 advantage of choosing faster words in two of three simulations. The training schedule stayed fixed.

## 2026-12-23 · 用实际答题速度打破平局

- [相同间隔、相同错后连对次数](docs/retry_rt.md)下优先练答得快的词。默认模拟中，相对等概率选择，结课少 0.098 个百分点，停练 30 天后多 0.234 个百分点，直译错误增加 0.109 个百分点。
- 三种模型均有短长期取舍，保留原调度。新增 `bash reproduce_all.sh --retry-rt`，包括原轨迹复核和反应时阈值测试。

### English

[Observed response speed](docs/retry_rt.md) helped rank simulated delayed gains within tied histories, with lower immediate performance and more literal-translation errors.

## 2026-12-23 · 保护其他指标后，选词还有多少改善空间

- [上界检验](docs/choice_limit.md)覆盖 276 种可见状态组合。按每张模拟词表分别保护七项指标，默认模型 D60 平均改善上界约 0.00151 个百分点，三个模型共同改善上界约 0.000000505 个百分点。
- 逐表留出后，两种目标仍分别有 11/24 和 13/24 张表至少一项退步。结果只适用于这类分配规则和已有模拟。保留原调度。新增 `bash reproduce_all.sh --choice-limit`。

### English

The [allocation bound](docs/choice_limit.md) leaves little room for common gains when every simulated list must preserve seven outcomes across three models. Some held-out lists still regressed.

## 2026-12-23 · 用两个词的历史做选择

- [冻结查表规则](docs/retry_choice.md)在 24 张新模拟词表上验证。默认模型中，细分连对次数相对粗分三类，D60 提高 0.07726 个百分点，D30 低 0.03696 个百分点，直译错误增加 0.03507 个百分点。约 99% 的 D60 增益来自两词距上次练习天数相同的对照。
- 取消额外间隔奖励后，D60 差值为负。九项预测一致才改选的规则并未改变任何选择。不更改调度。运行 `bash reproduce_all.sh --retry-choice` 离线复算。

### English

[Two-word choices](docs/retry_choice.md) improved D60 at a cost to D30 and literal-translation errors in the default simulation. Removing the spacing bonus reversed the D60 comparison.

## 2026-12-23 · 把另一词的机会成本计入错后加练

- [最后一次练哪个词](docs/retry_slot.md)对 24 张模拟词表逐词枚举 32 条产出历史。默认模型中，错后连对一次、隔 7 天再练的目标词，若另一个词隔 3 天，D60 净值为 +3.69 个百分点。若另一个词也隔 7 天，净值为 −1.60。
- [图表](docs/retry_slot.svg)区分结课时与停练 30 天后的排序。两词同间隔时，整表的反转方向取决于连对次数和奖励模型。固定 18 秒名额，另核对实际计费与每秒回报。保留原调度。
- 新增单进程入口 `bash reproduce_all.sh --retry-slot`，覆盖逐种子保存、混合日程回放、计费、汇总与绘图。

### English

The [paired allocation experiment](docs/retry_slot.md) compares a retry with another word in the same reserved slot. In the default simulation, the D60 net return for a seven-day gap after one recovery success changed from +3.69 to −1.60 percentage points when the alternative gap changed from three to seven days.

## 2026-12-23 · 错后练习、连续正确与反转

- [错误时点与加练回报](docs/error_timing.md)在同一词上比较只错一次与全对的历史。原式两组加练收益相同，按各自历史出现概率加权后，11 种日历均有 24/24 组先领先后落后。词群构成变化足以产生反转。
- [强度上限对照](docs/streak_cap.md)中，失败折扣模型下三连对相对一连对的 D60 额外收益差，在原上限为 −1.083 个百分点，仅提高识别强度上限后为 +1.822。没有得到通用的连对停止线。
- [自然练习记录与选词](docs/streak_policy.md)中，默认条件下加入错后连对档只改变 960 个名额中的 1 个，加入距末错天数改变 13 个。保留原调度。
- 新增 `bash reproduce_all.sh --error-timing` 单进程复算入口，覆盖精确路径、选词、上限和回放测试。结果均为模型内研究。

### English

[Error timing](docs/error_timing.md) can change the item mix enough to reverse short- and long-horizon comparisons, even when matched gains are identical. [Trace limits](docs/streak_cap.md) change the sign of the streak contrast. [Observed-history routing](docs/streak_policy.md) had limited support. No stopping threshold was adopted.

## 2026-12-22 · 训练历史、名单互换与最后一次练习

- [互换训练历史与选词名单](docs/history_exchange.md)。默认条件下长期增量选词相对组内 v3 排序的 D60 净差为 +0.304 个百分点。把取消额外间隔奖励的前史与名单同时代入，降为 −0.474。单换任一项仍为正。相对短期选词和相对组内 v3 可出现方向相反的换位。
- [固定日历](docs/history_calendar.md)只挪动第三轮、固定最后选词。默认模拟中晚组整表 D60 提高 1.014 个百分点，入选词最后一次练习的平均增量减少 1.178 个百分点。
- [更早的产出错误](docs/history_signal.md)在各自前史拟合时只改变了 2,880 个名额中的 52 个。匹配前史的基础表能改善两种替代模型的 D60，但牺牲结课成绩和直译错误，原版 v3 保持不变。
- 新增单进程复算 `bash reproduce_all.sh --history` 和离线检查 `bash reproduce_all.sh --net-check`。新实验按完整种子配对，含冻结表核验、状态互换、直接回放、保存恢复与候选排名检查。均为模拟研究。

### English

[Crossing training histories and selection lists](docs/history_exchange.md) revealed a joint reversal that neither change produced alone. [Moving one review](docs/history_calendar.md) improved whole-list performance while reducing the return from the final slot in the default simulation. [Earlier production errors](docs/history_signal.md) seldom changed the final choice. The original scheduler remains unchanged.

## 2026-12-22 · 长期净收益与短期、长期排序反转

- [最后一天的练习名额](docs/net_return.md)用 16 个开发种子估计增量，在九种设定各验证 24 个种子。默认模型下，相对短期选词，长期选词在 24/24 组结课落后、停练 30 天后领先。去除方向改变的名额后，仍有 10 组反转。相对完整 v3，九种设定都损失迁移并增加直译错误。保留原调度。
- [追加交叉检验](data/l2_net_crossover.json)用 16 个新种子固定前史，分别改变最后一次练习的间隔奖励。相对组内 v3，D60 均差方向随前史变化。默认模型的[逐日图](docs/net_return.svg)中，长期相对短期的均差在第 52 天首次转正。
- [固定日期的补救与习语纠错](docs/repair_results.md)分开比较动作、选题和实际耗时。补充[分流上限](docs/adaptive_order.md)与[挪动练习日](docs/last_pair.md)的对照。
- [批量评分](code/experiments/benchmark_l2_order.py)的 720 个候选单次实测快 118.4 倍，计入基础训练约 1.53 倍。原 27 个候选计入训练约 1.017 倍。复用成对重抽权重，长期选词实验缓存固定考期风险，逐词检查和原版对照保留。
- 运行 `bash reproduce_all.sh --net-check` 做离线检查。运行 `bash reproduce_all.sh --net-return` 重算长期净收益、交叉实验及图。以上是模拟结果。

### English

[Marginal practice returns](docs/net_return.md) show a short-to-long reversal against a short-horizon rule in 24 of 24 default simulations. A separate follow-up varies prior training and final-day spacing independently. Transfer declined and literal translation errors rose against full v3 across all nine settings, so the original scheduler remains in use. [Repair results](docs/repair_results.md) include the scoped performance measurements.

## 2026-12-22 · 练习顺序、间隔与长期表现

- [逐词分析](docs/order_items.md)区分整组排序和单词排序。在同时调低失败后的间隔奖励、放慢产出遗忘的模型中，32 对模拟有 30 对整体先领先后落后。原式下为 0 对。去掉由领先转为落后的词项差值，前述 30 对仍然换位。
- [练习顺序](docs/robust_order.md)比较六种固定排列与混合方案。先填空后产出的结课成绩较好，停练 30 天后的迁移在九种假设中有七种低于交替练习。
- [间隔奖励](docs/gain_grid.md)中，组合方案的第 60 天产出差在 19 种设定下 11 正、8 负。[练习量对照](docs/dose_control.md)显示，少用的时间主要来自首日排程空余。
- [复习日历](docs/review_calendar.md)分开比较同日考试与相同停练时长。[错峰实验](docs/staggered.md)记录了中途多练的次数和长期没有改善的结果。
- 旧时钟下的补弱反转仅供历史复现。补充[计时、计费、指标与筛选限制](docs/delayed_retrieval.md)。以上均为模拟，尚未证明教学效果。
- 在 Python 3.10 环境安装 `requirements.txt` 后，运行 `bash reproduce_all.sh --schedules` 重算本轮离线实验。该命令会更新本地结果文件。

### English

New studies compare [practice orders](docs/robust_order.md), [individual items](docs/order_items.md), [spacing gains](docs/gain_grid.md), [practice dose](docs/dose_control.md) and [test dates](docs/review_calendar.md). Aggregate reversals can persist after removing the differences of individual items that switched direction. The result depends on model assumptions. Use `bash reproduce_all.sh --schedules` to regenerate the simulation outputs.

## 2026-12-21 · 练习与状态分开计时

区分实际练习时刻和夜间状态更新，引入[配对时钟实验](docs/delayed_retrieval.md)，保留旧时钟以便复现历史结果。
