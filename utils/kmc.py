"""Keybord and Mouse Controller"""
import pyautogui
import pydirectinput
import random
import time


# ================================ DELETE ================================ #
# 需要将这部分代码独立出来
try:
    from utils._winkey import key_down, key_up, mouse_down, mouse_up, key_press  # NoQA
    _winio = True
except Exception:
    _winio = False

# 使用 scancodes 这部分逻辑应该放到 _winkey 中
scancodes = {
    'b': 0x30,
    'x': 0x2d,
    'space': 0x39,
    'shift': 0x2a,
    'F2': 0x3c,
    "F3": 0x3d,
    '0': 0x0b,
    '1': 0x02,
    '2': 0x03,
    '3': 0x04,
}

# ================================ DELETE ================================ #


class KeybordControl(object):

    def __init__(self,
                 character=None,
                 chars=None,
                 delay=None,
                 hold=False,
                 logger=None,
                 mode=0):

        self.is_press = False
        self.character = character
        self.chars = chars
        self.delay = delay
        self.hold = hold
        self.mode = mode
        self.logger = logger
        if self.mode == 0 and not _winio:
            self.mode = 1

    def log(self, msg):
        if self.logger:
            self.logger.debug(msg)

    def down(self, delay=None):
        if delay:
            time.sleep(delay/1000)
        if not self.is_press:
            self.log(f"press {self.character}")
            if self.chars is not None:
                self.character = random.choices(self.chars)[0]
            if self.mode == 1:
                pydirectinput.keyDown(self.character)
            elif self.mode == 0:
                key_down(scancode=scancodes[self.character])
            else:
                pyautogui.keyDown()
            self.is_press = True

    def up(self):
        if self.is_press:
            self.log(f'release {self.character}')
            if self.mode == 1:
                pydirectinput.keyUp(self.character)
            elif self.mode == 0:
                key_up(scancode=scancodes[self.character])
                pyautogui.keyUp(self.character)
            else:
                pyautogui.keyUp(self.character)
            self.is_press = False

    def press(self):
        self.down()
        time.sleep(0.05)
        self.up()

    def while_check(self):
        if self.hold and self.is_press:
            pyautogui.keyDown(self.character)


class MouseControl(object):
    def __init__(self, x=None, y=None, button=None, mode=2, logger=None):
        """
        mode:
            0: _winkey
            1: pydirectinput
            2: pyautogui
        """
        if x is None or y is None:
            x, y = pyautogui.position()
        self.x = x
        self.y = y
        self.is_press = False
        self.button = button
        self.mode = mode
        self.logger = logger

    def log(self, msg):
        if self.logger:
            self.logger.debug(msg)

    def down(self, x=None, y=None):
        x, y = pyautogui.position()
        if x is None and y is None:
            self.x = x
            self.y = y
        if not self.is_press:
            self.log(f"press {self.button}")
            if self.mode == 1:
                pydirectinput.mouseDown(self.x, self.y, button=self.button)
            elif self.mode == 2:
                pyautogui.mouseDown(self.x, self.y, button=self.button)
            self.is_press = True

    def up(self):
        if self.is_press:
            self.log(f"release {self.button}")
            if self.mode == 1:
                pydirectinput.mouseUp(self.x, self.y, button=self.button)
            elif self.mode == 2:
                pyautogui.mouseUp(self.x, self.y, button=self.button)
            self.is_press = False

    def while_check(self):
        if self.is_press:
            if self.mode == 0:
                mouse_down()
            elif self.mode == 2:
                pyautogui.mouseDown(self.x, self.y, button=self.button)
            elif self.mode == 1:
                pydirectinput.mouseDown(self.x, self.y, button=self.button)


def _mouse_scroll(count=1):
    # 来源 https://segmentfault.com/a/1190000044984906
    pyautogui.scroll(120*count)


def mouse_scroll_up(count=1):
    if count < 0:
        count = -count
    _mouse_scroll(count=count)


def mouse_scroll_down(count=1):
    if count < 0:
        count = -count
    _mouse_scroll(count=-count)
