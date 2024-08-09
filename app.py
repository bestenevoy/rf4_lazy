import qdarkstyle
from PySide6.QtCore import Signal, Slot
from PySide6.QtWidgets import QApplication, QMainWindow
import argparse
import time
import keyboard
import datetime
from src.desktop.main_app_ui import Ui_MainWindow
from src.desktop.app_state import AppState
from src.qt_rf4 import MainWorkThread
from utils import load_config
from utils import get_logger

parser = argparse.ArgumentParser(description="这是一个命令行参数示例")
parser.add_argument(
    "-c",
    "--client",
    type=str,
    help="选择客户端",
    default="client",
    choices=["client", "steam"],
)
parser.add_argument(
    "-sys",
    "--system",
    type=str,
    help="系统",
    default="win11",
    choices=["win11", "win10"],
)
parser.add_argument("--save_name", type=str, help="截图名称", default="test")

args = parser.parse_args()

hotkey_stop = "F2"
hotkey_start = "F3"
hotkey_screenshot = "F4"


class MainWindow(QMainWindow):

    start_signal = Signal(str)
    stop_signal = Signal()

    def __init__(self, logger, args):
        super(MainWindow, self).__init__()
        self.app_state = AppState()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.args = args
        self.logger = logger
        self.running = False
        self.rod_type = "spin_rod"

        self.fish_thread = None
        self.ui.power.clicked.connect(self.run_or_stop)
        self.ui.bottom_rod.toggled.connect(self.onRadioButtonToggled)
        self.ui.spin_rod.toggled.connect(self.onRadioButtonToggled)
        self.ui.float_rod.toggled.connect(self.onRadioButtonToggled)
        self.ui.unmarked_release_enabled.toggled.connect(self.app_state.on_unmarked_release_enabled)
        # 截图

        self.ui.screenshot.clicked.connect(self.screenshot)
        # self.init_main_work()

    def screenshot(self):
        screenshot_img_path = rf"./screenshots/{datetime.datetime.now().strftime('ss_rf4_%Y%m%d-%H%M%S.png')}"
        self.fish_thread.rf4.save_screenshot(screenshot_img_path)

    def init_main_work(self):
        self.fish_thread = MainWorkThread(self, app_state=self.app_state)
        self.fish_thread.exit_signal.connect(self.work_thread_stop)
        self.fish_thread.start()

    def onRadioButtonToggled(self):
        radioButton = self.sender()
        if radioButton.isChecked():
            self.rod_type = radioButton.objectName()

    def run_or_stop(self, *args):
        if not self.running:
            self.work_thread_start()
        else:
            self.work_thread_stop()

    @Slot()
    def work_thread_stop(self):
        self.ui.power.setText("启动 F3")
        self.ui.select_mode.setEnabled(True)
        self.running = False

    def work_thread_start(self):
        if not self.running:
            self.fish_thread.rf4.show_window()
            time.sleep(1.5)
            self.ui.power.setText("停止 F2")
            if not self.fish_thread:
                self.init_main_work()
            self.running = True
            self.ui.select_mode.setEnabled(False)


if __name__ == "__main__":
    import sys

    config = load_config()

    logger = get_logger(name="App", level=config["game"]["logger_level"])

    app = QApplication(sys.argv)

    # setup stylesheet
    app.setStyleSheet(qdarkstyle.load_stylesheet_pyside6())
    main_window = MainWindow(logger, args)
    keyboard.add_hotkey(hotkey_stop, main_window.work_thread_stop)
    keyboard.add_hotkey(hotkey_start, main_window.work_thread_start)

    main_window.show()
    sys.exit(app.exec())
