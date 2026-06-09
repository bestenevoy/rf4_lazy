import time
import pynput
import pyautogui
from PySide6.QtCore import QThread, Signal

from .state import State
from .desktop.app_state import AppState
from .rf4 import Rf4Window, Rf4NotReadyError


class MainWorkThread(QThread):
    exit_signal = Signal()

    def __init__(self, parent, app_state: AppState):
        super().__init__()
        self.root = parent
        self.app_state = app_state
        self.logger = self.root.logger
        self.rf4 = Rf4Window(logger=self.root.logger, args=self.root.args, app_state=app_state)
        self.exit = False
        self.is_hook = False  # 是否可能上钩
        self.next_bottom_rod = 1
        self.last_operation_time = None

    def run(self):
        # self.start_signal.emit(1)

        def change_rod_num(*args, **kwargs):
            """也算是水底杆特有的方法，只有按下去的时候才需要检测"""
            key = args[0]
            if not isinstance(key, pynput.keyboard.KeyCode):
                return
            key = key.char
            if key == '1':
                self.next_bottom_rod = 1
                self.is_hook = True
            elif key == '2':
                self.next_bottom_rod = 2
                self.is_hook = True
            elif key == '3':
                self.next_bottom_rod = 3
                self.is_hook = True
            if key == '0' or key == '`':
                # self.rf4.is_pause = True
                self.is_hook = False
                self.last_operation_time = time.time()
                self.next_bottom_rod = self.next_bottom_rod % 3 + 1

        listener = pynput.keyboard.Listener(on_press=change_rod_num)
        listener.start()

        while True:
            if self.exit:
                break
            if not self.root.running:
                self.rf4.stop_all()
                # start_signal = Signal(int)
                time.sleep(1)
                continue
            try:
                match self.root.rod_type:
                    case 'spin_rod':
                        self.rf4.spin_rod()
                    case 'float_rod':
                        self.rf4.float_rod()
                    case 'bottom_rod':
                        current_time = time.time()
                        if self.app_state.enable_bottom_poll:
                            # 如果启用了水底杆轮询，则需要检测是否需要切换水底杆
                            if not self.last_operation_time:
                                self.last_operation_time = current_time
                                continue
                            if not self.is_hook and (current_time - self.last_operation_time >= self.app_state.bottom_rod_interval):
                                self.last_operation_time = current_time  # 更新最后操作时间
                                self.logger.debug(f'当前拿起鱼竿=>{self.next_bottom_rod}')
                                pyautogui.press(str(self.next_bottom_rod))
                                time.sleep(1.5)
                                self.is_hook = self.rf4.is_fish_on_hook()
                                if not self.is_hook:
                                    self.rf4.stop_all()
                                    self.rf4.keyboard_0.press()
                                    continue
                            self.rf4.to_state(State.Bite)
                        if self.is_hook:
                            print("?????")
                            # 只要按下1，2，3, is_hook 必定为 True
                            self.rf4.bottom_rod()
                    case _:
                        pass

            except Rf4NotReadyError:
                self.exit_signal.emit()
            time.sleep(0.1)
