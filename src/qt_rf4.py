import time
from PySide6.QtCore import QThread, Signal
from .rf4 import Rf4Window, Rf4NotReadyError


class MainWorkThread(QThread):
    exit_signal = Signal()

    def __init__(self, parent, app_state):
        super().__init__()
        self.root = parent
        self.rf4 = Rf4Window(logger=self.root.logger, args=self.root.args, app_state=app_state)
        self.exit = False

    def run(self):
        # self.start_signal.emit(1)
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
                        self.rf4.bottom_rod()
                    case _:
                        pass
            except Rf4NotReadyError:
                self.exit_signal.emit()
            time.sleep(0.1)
