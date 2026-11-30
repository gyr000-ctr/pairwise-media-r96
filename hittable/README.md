# hittable

## 题面（可直接粘贴）

受击判定（多盒 + 优先级）。约束：多受击盒按优先级取首个命中且判定与逐盒测试一致（≤1e-12）；盒重叠区不重复计伤（伤害只结算一次）；判定必须保守（未命中不得误判，逐点可测）；盒缩放后判定一致（≤1e-12）；1 万次判定不超过 300 ms；非法盒尺寸可区分报错。 工作目录为仓库内的 hittable/。 验收：cd hittable && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd hittable && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
