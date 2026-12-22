# 更新日志 · Changelog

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
