# 用Exception模拟Return退出stack的行为


class LoxReturn(Exception):
    def __init__(self, value: object):
        self.value = value
