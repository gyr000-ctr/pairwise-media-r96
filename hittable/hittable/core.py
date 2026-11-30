"""hittable 核心 API（仅标准库）。

受击盒是轴对齐包围盒（AABB），表示为 ``(corner, corner, priority)``：

* ``corner`` 是 3 个有限实数，按坐标分量取 min/max 归一化，因此两个角点
  顺序无关；
* ``priority`` 是整数，数值越小优先级越高（越小越先结算）。

命中判定使用射线与 AABB 的 slab 算法。``HitTable.hit`` 对所有盒逐一测试后
取“任意命中”，与逐盒测试的结果完全一致（同一套 ``_ray_box`` 实现，无额外
容差或近似）。``resolve`` 在命中的盒中按 ``(priority, 输入顺序)`` 取第一个，
只结算一次，因此重叠区不会重复计伤。
"""

from __future__ import annotations

import math


class InvalidBoxSize(ValueError):
    """盒尺寸非法（零或负的边长、非有限值、角点数量错误等）。"""


def _finite_number(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("%s must be a real number, got %r" % (what, value))
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("%s must be finite, got %r" % (what, value))
    return value


def _vec3(value, what):
    try:
        items = tuple(value)
    except TypeError:
        raise TypeError("%s must be a 3-sequence, got %r" % (what, value)) from None
    if len(items) != 3:
        raise ValueError("%s must have exactly 3 components, got %d" % (what, len(items)))
    return tuple(_finite_number(v, "%s[%d]" % (what, i)) for i, v in enumerate(items))


def _ray_box(origin, direction, lo, hi):
    """返回射线是否与 AABB 相交（含边界，t >= 0）。

    这是唯一的判定实现；``hit``/``resolve`` 都复用它，所以多盒判定与
    逐盒测试逐位一致。“保守”体现在：只有 slab 区间确实非空且时间区间
    与 t >= 0 有交集时才返回 True，不会放大盒或加容差造成误判。
    """
    t_enter = -math.inf
    t_exit = math.inf

    ox, oy, oz = origin
    dx, dy, dz = direction
    for o, d, low, high in (
        (ox, dx, lo[0], hi[0]),
        (oy, dy, lo[1], hi[1]),
        (oz, dz, lo[2], hi[2]),
    ):
        if d == 0.0:
            # 与该轴平行：起点必须已经落在该轴 slab 内，否则永不命中。
            if o < low or o > high:
                return False
            continue
        inv = 1.0 / d
        t1 = (low - o) * inv
        t2 = (high - o) * inv
        if t1 > t2:
            t1, t2 = t2, t1
        if t1 > t_enter:
            t_enter = t1
        if t2 < t_exit:
            t_exit = t2
        if t_enter > t_exit:
            return False

    # 射线只考虑 t >= 0；起点在盒内时 t_enter < 0 <= t_exit，同样命中。
    return t_exit >= 0.0


class HitTable:
    """多受击盒表。"""

    __slots__ = ("_boxes",)

    def __init__(self, boxes):
        """构造。boxes 非空，每项为 ``(corner, corner, priority)``。"""
        if isinstance(boxes, (str, bytes)):
            raise TypeError("boxes must be a sequence of boxes")
        try:
            items = list(boxes)
        except TypeError:
            raise TypeError("boxes must be an iterable of boxes") from None
        if not items:
            raise ValueError("boxes must not be empty")

        parsed = []
        for index, box in enumerate(items):
            try:
                a, b, priority = box
            except (TypeError, ValueError):
                raise ValueError(
                    "box %d must be (corner, corner, priority), got %r" % (index, box)
                ) from None
            pa = _vec3(a, "box %d corner A" % index)
            pb = _vec3(b, "box %d corner B" % index)
            if isinstance(priority, bool) or not isinstance(priority, int):
                raise TypeError("box %d priority must be an int, got %r" % (index, priority))

            lo = tuple(min(pa[axis], pb[axis]) for axis in range(3))
            hi = tuple(max(pa[axis], pb[axis]) for axis in range(3))
            for axis in range(3):
                size = hi[axis] - lo[axis]
                if not (size > 0.0) or not math.isfinite(size):
                    raise InvalidBoxSize(
                        "box %d has invalid extent on axis %d: %r (must be > 0)"
                        % (index, axis, size)
                    )
            parsed.append((lo, hi, priority))

        self._boxes = tuple(parsed)

    @property
    def boxes(self):
        """归一化后的盒列表（只读副本）：``(min, max, priority)``。"""
        return [(lo, hi, pr) for lo, hi, pr in self._boxes]

    def count(self):
        """盒数量。"""
        return len(self._boxes)

    def hit(self, p, dirn):
        """射线 ``p + t*dirn (t >= 0)`` 是否命中任一受击盒。"""
        origin = _vec3(p, "p")
        direction = _vec3(dirn, "dirn")
        if direction == (0.0, 0.0, 0.0):
            raise ValueError("dirn must be non-zero")

        for lo, hi, _priority in self._boxes:
            if _ray_box(origin, direction, lo, hi):
                return True
        return False

    def resolve(self, p, dirn):
        """结算一次命中。

        返回命中的受击盒的优先级（``priority``）；数值越小优先级越高。
        重叠区只取优先级最高的第一个盒，伤害只结算一次。未命中返回 ``-1``。
        """
        origin = _vec3(p, "p")
        direction = _vec3(dirn, "dirn")
        if direction == (0.0, 0.0, 0.0):
            raise ValueError("dirn must be non-zero")

        best = None
        for index, (lo, hi, priority) in enumerate(self._boxes):
            if _ray_box(origin, direction, lo, hi):
                key = (priority, index)
                if best is None or key < best[0]:
                    best = (key, priority)
        return -1 if best is None else best[1]

    def scale(self, factor):
        """返回按 ``factor`` 等比缩放后的盒列表（不修改自身）。

        缩放后盒与查询点/方向同比例缩放时判定保持一致。
        """
        factor = _finite_number(factor, "factor")
        if factor <= 0.0:
            raise ValueError("factor must be > 0, got %r" % (factor,))
        return [
            (
                tuple(coord * factor for coord in lo),
                tuple(coord * factor for coord in hi),
                priority,
            )
            for lo, hi, priority in self._boxes
        ]


__all__ = ["HitTable", "InvalidBoxSize"]
