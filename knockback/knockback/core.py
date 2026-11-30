"""knockback 核心 API（初始未实现，仅标准库）。"""


class Knockback:
    def __init__(self, mass, damping):
        """构造"""
        raise NotImplementedError

    def impulse(self, j, dirn):
        """施加冲量"""
        raise NotImplementedError

    def advance(self, dt, walls):
        """推进"""
        raise NotImplementedError
