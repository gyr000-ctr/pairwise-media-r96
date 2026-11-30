# comboroute

## 题面（可直接粘贴）

连招路由（输入序列 + 取消窗口）。约束：输入序列匹配为最长前缀且与逐条规则匹配一致（≤1e-12）；取消窗口为半开区间，窗口外不得取消（可测）；分支优先级确定且同优先级按注册序；超时后序列重置为初始态（≤1e-12）；1 万次输入不超过 400 ms；非法规则可区分报错。 工作目录为仓库内的 comboroute/。 验收：cd comboroute && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd comboroute && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
