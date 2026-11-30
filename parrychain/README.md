# parrychain

## 题面（可直接粘贴）

连续格挡链（次数递增 + 衰减窗口）。约束：格挡窗口随连击次数收窄且与解析式 ≤1e-9（不得低于下限）；成功格挡后窗口重置计时（≤1e-12）；连续失败按衰减常数恢复（≤1e-9）；连击计数达到上限后不再收窄（可测）；10 万次判定不超过 300 ms；非法上限可区分报错。 工作目录为仓库内的 parrychain/。 验收：cd parrychain && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd parrychain && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
