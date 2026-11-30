"""parrychain 核心 API（连续格挡链，仅标准库）。

模型:
    window(n) = base_window * shrink ** min(n, cap)

其中 ``n`` 是当前连击次数。窗口随连击次数按 ``shrink`` 几何收窄，
在 ``cap`` 次后不再收窄；下限为 ``base_window * shrink ** cap``。
命中窗口的判定使用 ``dt <= window``，每次成功格挡后计时归零，
连续失败时连击次数逐次回退，窗口按同一衰减常数恢复。
"""

from __future__ import annotations

import math

__all__ = [
    "ParryChain",
    "ParryChainError",
    "InvalidBaseWindow",
    "InvalidShrink",
    "InvalidCap",
    "InvalidDelta",
]


class ParryChainError(ValueError):
    """parrychain 参数/输入非法基类（仍是 ValueError，便于统一捕获）。"""


class InvalidBaseWindow(ParryChainError):
    """base_window 非法。"""


class InvalidShrink(ParryChainError):
    """shrink 非法。"""


class InvalidCap(ParryChainError):
    """cap 非法。"""


class InvalidDelta(ParryChainError):
    """parry() 的时间增量非法。"""


def _as_finite_real(value, exc, name):
    """把 value 校验为有限的 float；bool 视为非法（它是 int 子类）。"""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise exc(f"{name} must be a real number, got {value!r}")
    number = float(value)
    if not math.isfinite(number):
        raise exc(f"{name} must be finite, got {value!r}")
    return number


class ParryChain:
    """连续格挡链。

    参数:
        base_window: 初始（未收窄）格挡窗口，必须为有限正数。
        shrink:     每层连击的窗口衰减系数，必须满足 0 < shrink < 1。
        cap:        连击次数上限，必须为 >= 1 的整数。
    """

    __slots__ = ("_base", "_shrink", "_cap", "_floor",
                 "_count", "_fail_streak", "_elapsed", "_window")

    def __init__(self, base_window, shrink, cap):
        self._base = _as_finite_real(base_window, InvalidBaseWindow, "base_window")
        if self._base <= 0.0:
            raise InvalidBaseWindow(
                f"base_window must be > 0, got {base_window!r}"
            )

        shrink_value = _as_finite_real(shrink, InvalidShrink, "shrink")
        if not 0.0 < shrink_value < 1.0:
            raise InvalidShrink(
                f"shrink must satisfy 0 < shrink < 1, got {shrink!r}"
            )
        self._shrink = shrink_value

        self._cap = self._validate_cap(cap)

        # 解析式下限: base * shrink ** cap
        self._floor = self._base * self._shrink ** self._cap

        self._count = 0        # 当前连击次数（0..cap）
        self._fail_streak = 0  # 当前连续失败次数
        self._elapsed = 0.0    # 距上次成功格挡（或 reset）的累计时间
        self._window = self._base  # 缓存当前窗口，避免每次 parry 重算幂

    @staticmethod
    def _validate_cap(cap):
        """校验 cap；不同类型/范围的非法值给出可区分的报错。"""
        if isinstance(cap, bool):
            raise InvalidCap(f"cap must be an integer, got bool {cap!r}")
        if isinstance(cap, float):
            if not math.isfinite(cap):
                raise InvalidCap(f"cap must be finite, got {cap!r}")
            if not cap.is_integer():
                raise InvalidCap(f"cap must be an integer, got {cap!r}")
            cap = int(cap)
        elif not isinstance(cap, int):
            raise InvalidCap(f"cap must be an integer, got {type(cap).__name__}")
        if cap < 1:
            raise InvalidCap(f"cap must be >= 1, got {cap!r}")
        return cap

    def _update_window(self):
        """按当前连击次数重算并缓存窗口（不低于解析式下限）。"""
        exponent = self._count if self._count < self._cap else self._cap
        value = self._base * self._shrink ** exponent
        self._window = value if value > self._floor else self._floor

    # ---- 查询 -------------------------------------------------------

    def window(self):
        """当前格挡窗口（float），不低于下限。"""
        return self._window

    def count(self):
        """当前连击次数（int，0 <= count <= cap）。"""
        return self._count

    def elapsed(self):
        """距上次成功格挡（或 reset）的累计时间（float）。"""
        return self._elapsed

    def timer(self):
        """elapsed() 的别名。"""
        return self._elapsed

    def cap(self):
        """连击次数上限（int）。"""
        return self._cap

    def floor(self):
        """窗口下限 base * shrink ** cap（float）。"""
        return self._floor

    # ---- 操作 -------------------------------------------------------

    def parry(self, dt):
        """以时间增量 dt 尝试一次格挡。

        当 ``dt <= window()`` 时格挡成功: 连击次数 +1（不超过 cap），
        连续失败清零，计时归零并返回 True；否则失败: 连击次数 -1
        （不低于 0），连续失败 +1，计时继续累计并返回 False。
        """
        delta = _as_finite_real(dt, InvalidDelta, "dt")
        if delta < 0.0:
            raise InvalidDelta(f"dt must be >= 0, got {dt!r}")

        self._elapsed += delta

        if delta <= self._window:
            if self._count < self._cap:
                self._count += 1
                self._update_window()
            self._fail_streak = 0
            self._elapsed = 0.0
            return True

        self._fail_streak += 1
        if self._count > 0:
            self._count -= 1
            self._update_window()
        return False

    def reset(self):
        """回到初始状态: 连击归零、计时归零、窗口恢复为 base_window。"""
        self._count = 0
        self._fail_streak = 0
        self._elapsed = 0.0
        self._window = self._base
