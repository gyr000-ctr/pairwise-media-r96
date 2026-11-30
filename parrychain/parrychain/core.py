"""parrychain 核心 API（初始未实现，仅标准库）。"""


class ParryChain:
    def __init__(self, base_window, shrink, cap):
        """构造"""
        raise NotImplementedError

    def window(self):
        """当前窗口"""
        raise NotImplementedError

    def parry(self, dt):
        """尝试格挡"""
        raise NotImplementedError

    def reset(self):
        """重置"""
        raise NotImplementedError
