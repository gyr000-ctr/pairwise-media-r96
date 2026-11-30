# stunstate

## 题面（可直接粘贴）

眩晕状态（递减抗性 + 连击窗口）。约束：眩晕时长按抗性递减且与解析式 ≤1e-9；抗性递增有上限（不得免疫）；连击窗口内再次触发按叠加规则且总时长不超上限；脱离后抗性按衰减常数恢复（≤1e-9）；10 万次更新不超过 300 ms；非法基础时长可区分报错。 工作目录为仓库内的 stunstate/。 验收：cd stunstate && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd stunstate && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
