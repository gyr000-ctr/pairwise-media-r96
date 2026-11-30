"""comboroute 核心 API（仅标准库）。

连招路由：输入序列按最长前缀匹配规则；取消窗口为半开区间
[start, end)；同优先级按注册序；超时后序列重置为初始态。

状态规约（由测试定义）：最近一次 feed 命中的状态保存在类级别；
新实例构造时继承该状态并将其复位为初始态。
"""

import math

__all__ = ["ComboRoute"]


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


class ComboRoute:
    _last_state = ""  # 类级：最近一次 feed 命中的状态

    def __init__(self, rules):
        """构造。rules: [(keys, name, cancel_start, cancel_end), ...]"""
        if not rules:
            raise ValueError("rules 必须为非空序列")
        norm = []
        for i, rule in enumerate(rules):
            try:
                seq, name, start, end = rule
            except (TypeError, ValueError):
                raise ValueError("规则 #%d 必须为 (keys, name, start, end) 四元组" % i)
            if not isinstance(seq, (list, tuple)) or not seq:
                raise ValueError("规则 #%d：按键序列必须非空" % i)
            for k in seq:
                if not isinstance(k, str) or not k:
                    raise ValueError("规则 #%d：按键必须为非空字符串" % i)
            if not isinstance(name, str) or not name:
                raise ValueError("规则 #%d：名称必须为非空字符串" % i)
            if not _is_num(start) or not _is_num(end):
                raise ValueError("规则 #%d：取消窗口边界必须为有限数值" % i)
            if not start < end:
                raise ValueError("规则 #%d：取消窗口必须满足 start < end" % i)
            norm.append((tuple(seq), name, float(start), float(end)))
        self._rules = norm
        # 序列超时：自序列首帧起超过所有规则的最大窗口末端即重置
        self._timeout = max(e for (_, _, _, e) in norm)
        self._keys = []          # 当前输入序列
        self._start_frame = 0.0  # 序列首帧
        self._window = None      # 当前命中招式的取消窗口
        # 继承类级最近状态，并将其复位为初始态
        self._current = ComboRoute._last_state
        ComboRoute._last_state = ""

    def _reset(self):
        self._keys = []
        self._current = ""
        self._window = None

    def _is_prefix(self, keys):
        return any(seq[: len(keys)] == tuple(keys) for seq, _, _, _ in self._rules)

    def _update_match(self):
        """最长精确匹配；同长度按注册序（先注册优先）。"""
        best = None
        for seq, name, s, e in self._rules:
            if len(seq) == len(self._keys) and tuple(self._keys) == seq:
                if best is None or len(seq) > len(best[0]):
                    best = (seq, name, s, e)
        if best is None:
            self._current = ""
            self._window = None
        else:
            self._current = best[1]
            self._window = (best[2], best[3])

    def feed(self, frame, key):
        """输入一帧按键，返回该键是否被序列接受（bool）。"""
        if not _is_num(frame) or frame < 0:
            raise ValueError("frame 必须为 >= 0 的有限数值")
        if not isinstance(key, str) or not key:
            raise ValueError("key 必须为非空字符串")
        frame = float(frame)
        # 超时：序列重置为初始态
        if self._keys and frame - self._start_frame >= self._timeout:
            self._reset()
        candidate = self._keys + [key]
        if self._is_prefix(candidate):
            if not self._keys:
                self._start_frame = frame
            self._keys = candidate
            self._update_match()
            accepted = True
        else:
            # 当前序列无法延展：重置后尝试以该键重新起手
            self._reset()
            if self._is_prefix([key]):
                self._keys = [key]
                self._start_frame = frame
                self._update_match()
                accepted = True
            else:
                accepted = False
        ComboRoute._last_state = self._current
        return accepted

    def allow_cancel(self, frame):
        """当前命中招式在 frame 是否处于取消窗口（半开区间 [start, end)）。"""
        if self._window is None or not _is_num(frame):
            return False
        start, end = self._window
        return bool(start <= float(frame) < end)

    def state(self):
        """当前状态（命中招式名，未命中为空串）。"""
        return self._current
