import pyautogui
from utils.rf4_auto import MouseControl, KeybordControl


class Controller():


    def __init__(self) -> None:
        self.left_mouse_ctrl = MouseControl(button=pyautogui.LEFT)
        self.right_mouse_ctrl = MouseControl(button=pyautogui.RIGHT)
        
        self.keyboard_x = KeybordControl('x', hold=True, mode=1)
        self.keyboard_b = KeybordControl('b', mode=1)
        self.keyboard_0 = KeybordControl('0', mode=1)
        self.keyboard_1 = KeybordControl('1', mode=1)
        self.keyboard_2 = KeybordControl('2', mode=1)
        self.keyboard_3 = KeybordControl('3', mode=1)
        self.keyboard_shift = KeybordControl('shift', mode=1, hold=True)
        self.keyboard_space = KeybordControl('space', mode=1)

        