"""comboroute 核心 API（初始未实现，仅标准库）。"""


class ComboRoute:
    def __init__(self, rules):
        """构造"""
        raise NotImplementedError

    def feed(self, frame, key):
        """输入"""
        raise NotImplementedError

    def state(self):
        """当前状态"""
        raise NotImplementedError
