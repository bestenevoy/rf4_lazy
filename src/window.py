import win32gui
import win32con
import pyautogui
from utils import get_abs_pos, get_logger
from utils import cost_time

from ctypes import windll


SetWindowPos = windll.user32.SetWindowPos
GetClientRect = windll.user32.GetClientRect
GetWindowRect = windll.user32.GetWindowRect
EnableWindow = windll.user32.EnableWindow

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0X0002
SWP_NOZORDER = 0x0004


class Window(object):

    WINDOW_NAME = "Russian Fishing 4"
    CLASS_NAME = "UnityWndClass"

    def __init__(self, logger=None):
        self.logger = logger if logger else get_logger(self.WINDOW_NAME)

        self.hwnd = self._get_hwnd()
        self.left = 0
        self.top = 0
        self.right = 0
        self.bottom = 0

        if self.left == 0 and self.bottom == 0:
            self.parse_window_position()
            self.logger.info(f"窗口位置:{self.left}, {self.top}, {self.right}, {self.bottom}")

    def parse_window_position(self):
        try:
            # 获取后台窗口的句柄，注意后台窗口不能最小化
            if self.hwnd is None: self._get_hwnd()  # NoQA
            # hwnd = win32gui.FindWindow("UnityWndClass",'Russian Fishing 4') #窗口的类名可以用Visual Studio的SPY++工具获取 <UnityWndClass>
            # 获取句柄窗口的大小信息
            self.left, self.top, self.right, self.bottom = win32gui.GetWindowRect(self.hwnd)
            return self.left, self.top, self.right, self.bottom
        except Exception as e:
            self.logger.info(f"请先打开游戏:{e}")
            if "无效的窗口句柄" in str(e):
                pyautogui.alert(text="请先打开游戏", title="消息提示")
                self.logger.info("程序结束2")
                exit(0)

    def region(self):
        return self.left, self.top, self.right, self.bottom

    def _get_hwnd(self):
        # UnityWndClass 也可以为 None
        self.hwnd = win32gui.FindWindow(self.CLASS_NAME, self.WINDOW_NAME)  # 窗口的类名可以用Visual Studio的SPY++工具获取
        return self.hwnd

    def parse_abs_pos(self, rel_pos):
        """从窗口相对坐标解析到屏幕绝对位置"""
        return get_abs_pos(rel_pos, (self.left, self.top))

    def _screenshot(self):
        return self._crop_region_by_abs(self.left, self.top, self.right-self.left, self.bottom-self.top)

    def save_screenshot(self, path):
        self._screenshot().save(path)

    def show_window(self):
        """显示窗口"""
        if self.hwnd == win32gui.GetForegroundWindow():
            return
        win32gui.ShowWindow(self.hwnd, win32con.SW_SHOW)
        win32gui.SetForegroundWindow(self.hwnd)

    def _crop_region_by_abs(self, left, top, width, height):
        """截取屏幕上的部分区域"""
        return pyautogui.screenshot(region=(left, top, width, height))

    @cost_time
    def crop_img(self, x1, y1, x2, y2, save_path=None):
        """
        args:
            x1, y1: 相对rf4窗口的起始位置
            x2, y2: 相对rf4窗口的结束位置
        """
        img = self._crop_region_by_abs(*self.parse_abs_pos((x1, y1)), x2-x1, y2-y1)
        if save_path:
            img.save(save_path)
        return img

    def locate_img(self, img, region=None, grayscale=True, confidence=0.9):
        """后面可以重写
        args:
            region: (x1, y1, x2, y2)
                    扫描指定区域
        """
        def _parse_region(region):
            if region is None:
                return None
            (x1, y1, x2, y2) = region
            width = x2-x1
            height = y2-y1
            x, y = self.parse_abs_pos((x1, y1))
            return (x, y, width, height)
        try:
            img = str(img)
            return pyautogui.locateOnScreen(img, confidence=confidence, region=_parse_region(region), grayscale=grayscale)
        except pyautogui.ImageNotFoundException:
            return None

    def match_color(self, rel_pos, color):
        """
        检测相对位置的颜色
        args:
            rel_pos: 相对位置
            color: rgb 三元组 或 rgba 四元组
        """
        abs_p = self.parse_abs_pos(rel_pos)
        return pyautogui.pixelMatchesColor(*abs_p, color, tolerance=0)

    def move_window(self, x: int, y: int):
        """移动窗口到坐标(x, y)

        Args:
            x (int): 横坐标
            y (int): 纵坐标
        """
        hwnd = self.hwnd
        SetWindowPos(hwnd, 0, x, y, 0, 0, SWP_NOSIZE | SWP_NOZORDER)
        self.parse_window_position()

    def expand_region(self, region, padding=10):
        r = region
        p = padding
        return (r[0] - p, r[1] - p, r[2] + p, r[3] + p)

    def center(self):
        return (self.left + self.right) // 2, (self.top + self.bottom) // 2

    def mouse_to_center(self):
        x, y = self.center()
        return pyautogui.moveTo(x, y)
