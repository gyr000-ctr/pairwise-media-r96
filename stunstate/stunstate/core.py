"""stunstate 核心 API（初始未实现，仅标准库）。"""


class StunState:
    def __init__(self, base, resist_gain, cap):
        """构造"""
        raise NotImplementedError

    def apply(self, now):
        """施加"""
        raise NotImplementedError

    def tick(self, now):
        """推进"""
        raise NotImplementedError

    def stunned(self, now):
        """是否眩晕"""
        raise NotImplementedError
