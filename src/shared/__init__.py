from dataclasses import dataclass


@dataclass
class Region:
    """所有区域满足此对象格式
    Usage:
        region = Region(x1, y1, x2, y2)
    """
    left: int
    top: int
    right: int
    bottom: int


class BaseScriptError(Exception):
    pass


class BaseWindowError(BaseScriptError):
    pass


class NotOpenWindowError(BaseWindowError):
    """没有打开窗口"""
