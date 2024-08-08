from . import ghostbox
import logging
import pydirectinput


logger = logging.getLogger('kmbox')
logger.setLevel(level=logging.INFO)


class KmboxUsecase(object):

    def __init__(self, logger=None):
        if not logger:
            logger = logging.getLogger('kmbox')
            logger.setLevel(level=logging.INFO)
        self.logger = logger
        self.is_available = ghostbox.opendevice(0)
        ghostbox.setmousemovementmode(2)
        msg = '已检测到 KM-Box 硬件设备' if self.is_available else '没有检测到 KM-Box 硬件设备'
        self.logger.info(msg)

    def key_down(self, name):
        pass

    def key_up(self, name):
        pass

    def mouse_down(self, name):
        pass

    def mouse_up(self, name):
        pass

    def moveTo(self, x, y, *, duration=0):
        x = x if x > 0 else 1
        y = y if y > 0 else 1

        try:
            return ghostbox.movemouseto(x, y)
        except OSError as e:
            self.logger.error(f"KM-Box {e}")
            pydirectinput.moveTo(x, y)

    def moveRel(self, x, y, *, duration=0):
        x = ghostbox.getmousex() + x
        y = ghostbox.getmousey() + y
        self.moveTo(x, y)

    def mouse_scroll(self, count=1):
        pass

    def mouse_move_relative(self, x, y):
        pass
