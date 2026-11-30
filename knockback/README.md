# knockback

## 题面（可直接粘贴）

击退（质量与衰减 + 碰撞）。约束：击退初速 = 冲量/质量 且与解析式 ≤1e-9；速度按指数衰减且位移积分与解析 ≤1e-9；撞到障碍时按法线反射并损失能量（≤1e-12 守恒违反）；质量为 0 可区分报错；10 万次更新不超过 300 ms；非法冲量可区分报错。 工作目录为仓库内的 knockback/。 验收：cd knockback && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd knockback && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：游戏开发
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
