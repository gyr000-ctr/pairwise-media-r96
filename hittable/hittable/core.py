"""hittable 核心 API（初始未实现，仅标准库）。"""


class HitTable:
    def __init__(self, boxes):
        """构造"""
        raise NotImplementedError

    def hit(self, p, dirn):
        """判定"""
        raise NotImplementedError

    def resolve(self, p, dirn):
        """结算"""
        raise NotImplementedError
