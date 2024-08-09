import pyautogui
from utils.kmc import MouseControl, KeybordControl


class Controller():

    def __init__(self, logger=None) -> None:

        self.left_mouse_ctrl = MouseControl(button=pyautogui.LEFT, logger=logger)
        self.right_mouse_ctrl = MouseControl(button=pyautogui.RIGHT, logger=logger)

        self.keyboard_x = KeybordControl('x', hold=True, mode=1, logger=logger)
        self.keyboard_b = KeybordControl('b', mode=1, logger=logger)
        self.keyboard_f = KeybordControl('f', mode=1, logger=logger)
        self.keyboard_0 = KeybordControl('0', mode=1, logger=logger)
        self.keyboard_1 = KeybordControl('1', mode=1, logger=logger)
        self.keyboard_2 = KeybordControl('2', mode=1, logger=logger)
        self.keyboard_3 = KeybordControl('3', mode=1, logger=logger)
        self.keyboard_shift = KeybordControl('shift', mode=1, logger=logger, hold=True)
        self.keyboard_space = KeybordControl('space', mode=1, logger=logger)
        self.keyboard_backspace = KeybordControl('backspace', mode=1, logger=logger)
