"""knockback 核心 API（仅使用 Python 标准库）。

物理模型
--------
质量为 ``m`` 的质点受线性粘性阻尼，``damping`` 即速率常数 λ（> 0）：

    dv/dt = -λ v      解为  v(t) = v0 · e^(-λt)
    dx/dt = v         解为  x(t) = x0 + v0 · (1 - e^(-λt)) / λ

``advance`` 的每一步都直接套用上述闭式解，而不是做数值积分，因此无论
步长取多少，速度衰减与位移积分都与解析式一致（仅含浮点舍入误差）；
多步推进的位移按几何级数严格望远镜展开，同样收敛到闭式解。

障碍（walls）
-------------
walls 是一个可迭代对象，每个障碍为一个数值元组：

    (px, py)             半径为 0 的圆形障碍（点），仅当轨迹恰好经过时碰撞
    (cx, cy, r)          圆形障碍，r > 0
    (ax, ay, nx, ny)     无限直线墙，过点 a，法线 n（自动归一化），
                         法线指向禁止进入的一侧

碰撞在连续时间上求解：沿精确轨迹求最早碰撞时刻，先把质点推进到碰撞
点并吸附到接触面，再按接触面法线反射速度（v' = v - 2(v·n)n），随后
继续推进剩余时间。反射为完全弹性反射，动能在反射前后守恒（误差仅为
浮点舍入，量级 1e-16）；系统整体的能量损失全部来自指数阻尼。

异常
----
所有参数错误都继承自 :class:`KnockbackError`（它同时是 ``ValueError``），
其中零质量与非法冲量使用可相互区分的专用异常类型。
"""

import math

__all__ = [
    "Knockback",
    "KnockbackError",
    "ZeroMassError",
    "InvalidImpulseError",
]


class KnockbackError(ValueError):
    """knockback 模块所有参数错误的基类（本身也是 ValueError）。"""


class ZeroMassError(KnockbackError):
    """质量非法（为 0 或负数），无法由冲量确定速度。"""


class InvalidImpulseError(KnockbackError):
    """冲量非法（负数或 NaN/inf 等非有限值）。"""


def _finite(value, name):
    """把 value 转成有限 float，否则抛出 KnockbackError。"""
    if not isinstance(value, (int, float)):
        raise KnockbackError(f"{name} 必须是数值类型，得到 {type(value).__name__}")
    result = float(value)
    if not math.isfinite(result):
        raise KnockbackError(f"{name} 必须是有限数")
    return result


def _as_vec2(value, name):
    """把 value 转成二维有限 float 向量。"""
    try:
        x, y = value
    except (TypeError, ValueError) as exc:
        raise KnockbackError(f"{name} 必须是二维向量") from exc
    return _finite(x, f"{name}[0]"), _finite(y, f"{name}[1]")


class Knockback:
    """带指数阻尼与障碍反射的二维击退质点。"""

    # 单次 advance 内反射次数的安全上限，防止病态几何造成死循环。
    _MAX_BOUNCES = 1024

    def __init__(self, mass, damping):
        """质量 mass > 0，阻尼速率常数 damping > 0，否则抛出 ValueError。"""
        m = _finite(mass, "mass")
        if m <= 0.0:
            raise ZeroMassError(
                "mass 必须为正数：质量为 0（或负数）时冲量无法确定速度"
            )
        lam = _finite(damping, "damping")
        if lam <= 0.0:
            raise KnockbackError("damping 必须为正数（指数衰减速率常数）")
        self._m = m
        self._lam = lam
        self._x = [0.0, 0.0]
        self._v = [0.0, 0.0]

    # ------------------------------------------------------------------ 状态
    def position(self):
        """当前位置，返回 float 二元组。"""
        return (self._x[0], self._x[1])

    def velocity(self):
        """当前速度，返回 float 二元组。"""
        return (self._v[0], self._v[1])

    # ------------------------------------------------------------------ 冲量
    def impulse(self, j, dirn):
        """施加大小为 j、方向为 dirn 的冲量。

        速度增量为 ``(j / mass) · dirn/|dirn|``，累加到当前速度上。
        j 必须为非负有限数（负数 / NaN / inf 抛 InvalidImpulseError），
        dirn 必须是非零二维有限向量。返回施加后的速度二元组。
        """
        if not isinstance(j, (int, float)):
            raise InvalidImpulseError(
                f"冲量必须是数值类型，得到 {type(j).__name__}"
            )
        mag = float(j)
        if not math.isfinite(mag) or mag < 0.0:
            raise InvalidImpulseError("冲量必须为非负有限数")
        dx, dy = _as_vec2(dirn, "dirn")
        norm = math.hypot(dx, dy)
        if norm == 0.0:
            raise KnockbackError("dirn 不能是零向量")
        scale = mag / self._m / norm
        self._v[0] += dx * scale
        self._v[1] += dy * scale
        return (self._v[0], self._v[1])

    # ------------------------------------------------------------------ 推进
    def advance(self, dt, walls):
        """推进 dt 时间，walls 为障碍元组序列（见模块文档）。

        无碰撞段使用闭式解精确推进；发生碰撞时在精确碰撞时刻反射并
        继续推进剩余时间。返回推进后的位置二元组。dt 必须为非负有限数。
        """
        if not isinstance(dt, (int, float)):
            raise KnockbackError(f"dt 必须是数值类型，得到 {type(dt).__name__}")
        remain = float(dt)
        if not math.isfinite(remain):
            raise KnockbackError("dt 必须是有限数")
        if remain < 0.0:
            raise KnockbackError("dt 不能为负数")

        parsed = [self._parse_wall(w) for w in walls]
        lam = self._lam
        x, v = self._x, self._v

        bounces = 0
        while remain > 0.0:
            # 位移参数 d：x(t) = x0 + d · v0，d 满程对应 t = remain。
            d_full = (1.0 - math.exp(-lam * remain)) / lam

            hit = self._next_collision(x, v, parsed, d_full)
            if hit is None:
                decay = math.exp(-lam * remain)
                x[0] += v[0] * d_full
                x[1] += v[1] * d_full
                v[0] *= decay
                v[1] *= decay
                break

            d_hit, wall = hit
            if d_hit <= 0.0:
                t_hit = 0.0
                decay = 1.0
            else:
                # d = (1 - e^-λt)/λ  =>  t = -ln(1 - λd)/λ
                t_hit = -math.log1p(-lam * d_hit) / lam
                decay = math.exp(-lam * t_hit)

            x[0] += v[0] * d_hit
            x[1] += v[1] * d_hit
            v[0] *= decay
            v[1] *= decay
            self._reflect(x, v, wall)

            remain -= t_hit
            bounces += 1
            if bounces >= self._MAX_BOUNCES:
                # 兜底：阻尼下速度已趋零，剩余时间按自由飞行处理。
                if remain > 0.0:
                    d_rest = (1.0 - math.exp(-lam * remain)) / lam
                    e_rest = math.exp(-lam * remain)
                    x[0] += v[0] * d_rest
                    x[1] += v[1] * d_rest
                    v[0] *= e_rest
                    v[1] *= e_rest
                break

        return (x[0], x[1])

    # -------------------------------------------------------------- 障碍解析
    @staticmethod
    def _parse_wall(wall):
        try:
            size = len(wall)
        except TypeError as exc:
            raise KnockbackError("wall 必须是元组形式的障碍") from exc

        if size == 2:
            px, py = wall
            return ("circle", _finite(px, "wall[0]"), _finite(py, "wall[1]"), 0.0)
        if size == 3:
            cx, cy, r = wall
            cx = _finite(cx, "wall[0]")
            cy = _finite(cy, "wall[1]")
            r = _finite(r, "wall[2]")
            if r <= 0.0:
                raise KnockbackError(
                    "圆形障碍半径必须为正（半径 0 的点障碍请用二元组）"
                )
            return ("circle", cx, cy, r)
        if size == 4:
            ax, ay, nx, ny = wall
            ax = _finite(ax, "wall[0]")
            ay = _finite(ay, "wall[1]")
            nx = _finite(nx, "wall[2]")
            ny = _finite(ny, "wall[3]")
            norm = math.hypot(nx, ny)
            if norm == 0.0:
                raise KnockbackError("直线墙法线不能是零向量")
            return ("line", ax, ay, nx / norm, ny / norm)
        raise KnockbackError("wall 元组长度只能是 2（点）/3（圆）/4（直线墙）")

    # -------------------------------------------------------------- 碰撞求解
    @staticmethod
    def _next_collision(x, v, walls, d_full):
        """返回 (d_hit, wall)，d_hit 为位移参数；无碰撞返回 None。"""
        best = None
        vx, vy = v
        for wall in walls:
            kind = wall[0]
            if kind == "line":
                _, ax, ay, nx, ny = wall
                s0 = nx * x[0] + ny * x[1] - (nx * ax + ny * ay)
                vn = nx * vx + ny * vy
                if vn <= 0.0:
                    continue  # 正在远离墙的合法一侧
                if s0 >= 0.0:
                    d_hit = 0.0  # 已嵌入且仍在挤入，立即反射
                else:
                    d_hit = -s0 / vn
                    if not (0.0 < d_hit <= d_full):
                        continue
            else:
                _, cx, cy, r = wall
                wx = x[0] - cx
                wy = x[1] - cy
                wv = wx * vx + wy * vy
                dist2 = wx * wx + wy * wy
                if dist2 <= r * r:
                    if wv >= 0.0:
                        continue  # 在圆内但正在离开
                    d_hit = 0.0
                else:
                    if wv >= 0.0:
                        continue  # 正在远离圆心
                    a = vx * vx + vy * vy
                    if a == 0.0:
                        continue
                    b = 2.0 * wv
                    c = dist2 - r * r
                    disc = b * b - 4.0 * a * c
                    if disc < 0.0:
                        continue
                    d_hit = (-b - math.sqrt(disc)) / (2.0 * a)
                    if not (0.0 < d_hit <= d_full):
                        continue
            if best is None or d_hit < best[0]:
                best = (d_hit, wall)
        return best

    @staticmethod
    def _reflect(x, v, wall):
        """吸附到接触面并按法线做完全弹性反射。"""
        vx, vy = v
        if wall[0] == "line":
            _, ax, ay, nx, ny = wall
            s = nx * x[0] + ny * x[1] - (nx * ax + ny * ay)
            x[0] -= s * nx  # 吸附到墙平面
            x[1] -= s * ny
            vn = nx * vx + ny * vy
            k = 2.0 * vn
            v[0] = vx - k * nx
            v[1] = vy - k * ny
        else:
            _, cx, cy, r = wall
            wx = x[0] - cx
            wy = x[1] - cy
            dist = math.hypot(wx, wy)
            if dist == 0.0:
                # 退化情形（点障碍且质点恰在障碍点）：法线取速度反方向。
                speed = math.hypot(vx, vy)
                nx, ny = (-vx / speed, -vy / speed) if speed > 0.0 else (1.0, 0.0)
            else:
                nx, ny = wx / dist, wy / dist
            x[0] = cx + r * nx  # 吸附到圆周
            x[1] = cy + r * ny
            vn = nx * vx + ny * vy
            k = 2.0 * vn
            v[0] = vx - k * nx
            v[1] = vy - k * ny
