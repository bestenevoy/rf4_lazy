import logging
import random
from datetime import datetime
import pyautogui as gui
from threading import Timer
from typing import Callable
import tomlkit
import pydirectinput
import time


from asyncio.coroutines import iscoroutinefunction


def get_logger(level='INFO',name='rf4'):
    _level = logging.INFO
    if level == 'INFO':
        _level = logging.INFO
    elif level == 'DEBUG':
        _level = logging.DEBUG
    else:
        _level = logging.INFO
    logging.basicConfig(level = _level,format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(name)
    logger.setLevel(level = logging.INFO)
    log_filename = datetime.now().strftime("rf4-%Y-%m-%d.log")
    handler = logging.FileHandler(log_filename, encoding='utf-8')
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def load_config():
    with open('./config.toml', encoding='utf-8') as f:
        config = tomlkit.load(f)
    return config


"""mouse
需要移动到操作库
"""

def _mouse_scroll(count=1):
    # 来源 https://segmentfault.com/a/1190000044984906
    gui.scroll(120*count)


def mouse_scroll_up(count=1):
    if count < 0: 
        count = -count
    _mouse_scroll(count=count)


def mouse_scroll_down(count=1):
    if count < 0: 
        count = -count
    _mouse_scroll(count=-count)

"""position"""

def get_abs_pos(rel_pos, start_pos):
    # rel_pos: (x1,y1), relative_position
    # start_pos: (x,y)
    return (rel_pos[0]+start_pos[0], rel_pos[1]+start_pos[1])



def random_delay_ms(start=100, end=1500):
    return random.randrange(start, end)


def debounce(fn: Callable, delay:int=1) -> Callable:
    """
    args:
        fn: Callable
        delay: int second
    """
    timeout: Timer = None

    def _debounce(*args, **kwargs):
        nonlocal timeout, delay
        if timeout is not None:
            timeout.cancel()
        timeout = Timer(delay, fn, args, kwargs)
        timeout.start()

    def cancel():
        nonlocal timeout
        if timeout is not None:
            timeout.cancel()

    return _debounce, cancel


class MouseShake():

    def __init__(self, duration=0.45, strength=1, _range=[-50, 50]) -> None:
        self.duration = duration
        self.strength = strength
        self._range = range(*_range)

    
    def start(self, n=10):
        # x, y = pyautogui.position()
        offset_random = random.choice(self._range)
        if offset_random < self._range[-1] / 2:
            n = 5
        if abs(offset_random) < self._range[-1] / 10 or abs(offset_random)<n:
            return
        offset_x = random.choice(self._range) * self.strength
        offset_y = random.choice(self._range) * self.strength
        # offset_x = offset_random + x
        # offset_y = offset_random + y
        step_time = self.duration / n / 2
        axis = random_path((0,0), (offset_x, offset_y), n)
        for off_x, off_y in axis:
            pydirectinput.moveRel(xOffset=off_x, yOffset=off_y)
            time.sleep(step_time)
        # axis = random_path((0,0), (-offset_x, -offset_y), n)
        axis = [(-x, -y) for x,y in axis]
        for off_x, off_y in axis:
            pydirectinput.moveRel(xOffset=off_x, yOffset=off_y)
        # pydirectinput.moveTo(x,y)
        
    def random_shake(self):
        if random.randint(0, 100) > 50:
            self.start()


def random_path(point1, point2, n):
    x1,y1 = point1
    x2,y2 = point2
    x_flag = 1
    y_flag = 1
    abs_x = x2 - x1
    abs_y = y2 - y1
    if abs_x < 0:
        x_flag = -1
        abs_x = abs(abs_x)
    if abs_y < 0:
        y_flag = -1
        abs_y = abs(abs_y)

    abs_x_s = [i for i in range(abs_x)]
    abs_y_s = [i for i in range(abs_y)]
    random_X = random.choices(abs_x_s,k=n-1)
    random_Y = random.choices(abs_y_s,k=n-1)

    random_X.sort()
    random_Y.sort()
    random_X = random_X if x_flag > 0 else [-i for i in random_X]
    random_Y = random_Y if y_flag > 0 else [-i for i in random_Y]
    random_X.append(x2)
    random_Y.append(y2)
    # import matplotlib.pyplot as plt
    # plt.figure()
    # # 绘制线条
    # plt.plot(random_X, random_Y, marker='o', linestyle='-', color='blue')
    # plt.show()
    return list(zip(random_X, random_Y))

def hex_to_rgb(value):
    value = value.lstrip('#')
    lv = len(value)
    return tuple(int(value[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))


def rgb_to_hex(rgb):
    return '#%02x%02x%02x' % rgb



def cost_time(func):
    def fun(*args, **kwargs):
        t = time.perf_counter()
        result = func(*args, **kwargs)
        print(f'func {func.__name__} cost time:{time.perf_counter() - t:.8f} s')
        return result

    async def func_async(*args, **kwargs):
        t = time.perf_counter()
        result = await func(*args, **kwargs)
        print(f'func {func.__name__} cost time:{time.perf_counter() - t:.8f} s')
        return result

    if iscoroutinefunction(func):
        return func_async
    else:
        return fun