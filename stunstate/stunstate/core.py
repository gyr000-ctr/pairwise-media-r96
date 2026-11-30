"""stunstate 核心 API（眩晕状态：递减抗性 + 连击窗口，仅标准库）。

规则：
- 眩晕时长按抗性递减：duration = base / resist（解析式，确定性）。
- 每次 apply 抗性增加 resist_gain，但有上限 resist_max = 1 + cap / base，
  因此时长下限为 base / resist_max > 0，永远不会免疫。
- 连击窗口（仍处于眩晕中）内再次 apply：剩余时长与新时长叠加，
  且从当前时刻起的总时长不超过 cap。
- 脱离眩晕后，抗性按衰减常数指数恢复：resist -> 1 + (resist-1)*exp(-k*dt)。
"""

import math

__all__ = ["StunState"]

# 抗性衰减常数（每秒）
_DECAY = 0.5


def _check_finite(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("%s 必须是实数，得到 %r" % (name, value))
    if not math.isfinite(value):
        raise ValueError("%s 必须是有限实数，得到 %r" % (name, value))
    return float(value)


class StunState:
    def __init__(self, base, resist_gain, cap):
        """构造：base 基础眩晕时长，resist_gain 每次施加的抗性增量，cap 总时长上限。"""
        base = _check_finite("base", base)
        resist_gain = _check_finite("resist_gain", resist_gain)
        cap = _check_finite("cap", cap)
        if base <= 0.0:
            raise ValueError("非法基础时长：base 必须为正数，得到 %r" % base)
        if resist_gain < 0.0:
            raise ValueError("非法抗性增量：resist_gain 必须非负，得到 %r" % resist_gain)
        if cap < base:
            raise ValueError("非法上限：cap 必须不小于 base，得到 cap=%r, base=%r" % (cap, base))
        self._base = base
        self._resist_gain = resist_gain
        self._cap = cap
        # 抗性上限：保证最短时长 base / resist_max > 0（不得免疫）
        self._resist_max = 1.0 + cap / base
        self._resist = 1.0
        self._end = float("-inf")  # 当前眩晕结束时刻
        self._duration = 0.0       # 最近一次施加赋予的总时长
        self._last = 0.0           # 最近一次状态变更时刻

    def apply(self, now):
        """在时刻 now 施加眩晕；连击窗口内叠加且总时长不超 cap。返回本次总时长。"""
        now = _check_finite("now", now)
        dur = self._base / self._resist
        if now < self._end:
            # 连击窗口内：剩余时长叠加，总时长（自 now 起）不超上限
            end = min(self._end + dur, now + self._cap)
        else:
            end = now + min(dur, self._cap)
        self._duration = end - now
        self._end = end
        self._resist = min(self._resist + self._resist_gain, self._resist_max)
        self._last = now
        return self._duration

    def tick(self, now):
        """推进到时刻 now：脱离眩晕后抗性按衰减常数恢复。返回 self。"""
        now = _check_finite("now", now)
        if now > self._last:
            start = self._last if self._last > self._end else self._end
            dt = now - (start if start > self._last else self._last)
            if dt > 0.0:
                self._resist = 1.0 + (self._resist - 1.0) * math.exp(-_DECAY * dt)
            self._last = now
        return self

    def stunned(self, now):
        """时刻 now 是否处于眩晕状态（bool）。"""
        now = _check_finite("now", now)
        return bool(now < self._end)

    def resist(self):
        """当前抗性（float，初始 1.0）。"""
        return float(self._resist)

    def duration(self):
        """最近一次施加的眩晕总时长（float，不超过 cap）。"""
        return float(self._duration)

    def cap(self):
        """总时长上限。"""
        return self._cap
