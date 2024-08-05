import logging
import random
from datetime import datetime
from threading import Timer
from typing import Callable
import tomlkit
# import pydirectinput
import os
import time
from .libs.kmbox import KmboxUsecase
from asyncio.coroutines import iscoroutinefunction


def get_logger(level="INFO", name="rf4"):
    _level = logging.INFO
    if level == "INFO":
        _level = logging.INFO
    elif level == "DEBUG":
        _level = logging.DEBUG
    else:
        _level = logging.INFO
    logging.basicConfig(
        level=_level, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    logger = logging.getLogger(name)
    logger.setLevel(level=_level)
    log_filename = datetime.now().strftime("rf4-%Y-%m-%d.log")
    handler = logging.FileHandler(log_filename, encoding="utf-8")
    handler.setLevel(_level)
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    try:
        logging.getLogger("comtypes").setLevel(level=logging.WARNING)
    except Exception:
        pass
    return logger


"""position"""


def get_abs_pos(rel_pos, start_pos):
    # rel_pos: (x1,y1), relative_position
    # start_pos: (x,y)
    return (rel_pos[0] + start_pos[0], rel_pos[1] + start_pos[1])


def random_delay_ms(start=100, end=1500):
    return random.randrange(start, end)


def random_sleep(mu, fluctuate=50):
    """ms 毫秒"""
    second = random.uniform(mu - 50, mu + 50)
    time.sleep(second / 1000)


def debounce(fn: Callable, delay=1) -> Callable:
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


class MouseShake:
    def __init__(self, duration=0.45, strength=1, _range=[-50, 50]) -> None:
        self.duration = duration
        self.strength = strength
        self.kmbox = KmboxUsecase()
        self._range = range(*_range)

    def start(self, n=10):
        # import pyautogui

        # x, y = pyautogui.position()
        offset_random = random.choice(self._range)
        if offset_random < self._range[-1] / 2:
            n = 5
        if abs(offset_random) < self._range[-1] / 10 or abs(offset_random) < n:
            return
        offset_x = random.choice(self._range) * self.strength
        offset_y = random.choice(self._range) * self.strength
        # offset_x = offset_random + x
        # offset_y = offset_random + y
        # step_time = self.duration / n / 2

        self.kmbox.moveRel(offset_x, offset_y)
        time.sleep(self.duration)
        self.kmbox.moveRel(-offset_x, -offset_y)
        # axis = random_path((0, 0), (offset_x, offset_y), n)
        # for off_x, off_y in axis:
        #     # pyautogui.moveRel(xOffset=off_x, yOffset=off_y)
        #     ghostbox.movemouserelative(off_x, off_y)
        #     # pydirectinput.moveRel(xOffset=off_x, yOffset=off_y)
        #     time.sleep(step_time)
        # # axis = random_path((0,0), (-offset_x, -offset_y), n)
        # axis = [(-x, -y) for x, y in axis]
        # for off_x, off_y in axis:
        #     # pyautogui.moveRel(xOffset=off_x, yOffset=off_y)
        #     ghostbox.movemouserelative(off_x, off_y)
        #     time.sleep(step_time)

    def random_shake(self):
        if random.randint(0, 100) > 50:
            self.start()


def random_path(point1, point2, n):
    x1, y1 = point1
    x2, y2 = point2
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
    if len(abs_x_s) < n - 1 or len(abs_y_s) < n - 1:
        print("random_path error")
        print(abs_x_s)
        print(abs_y_s)
    random_X = random.choices(abs_x_s, k=n - 1)
    random_Y = random.choices(abs_y_s, k=n - 1)

    random_X.sort()
    random_Y.sort()
    random_X = random_X if x_flag > 0 else [-i for i in random_X]
    random_Y = random_Y if y_flag > 0 else [-i for i in random_Y]
    random_X.append(x2)
    random_Y.append(y2)

    return list(zip(random_X, random_Y))


def hex_to_rgb(value):
    value = value.lstrip("#")
    lv = len(value)
    return tuple(int(value[i: i + lv // 3], 16) for i in range(0, lv, lv // 3))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % rgb


def cost_time(func):
    def fun(*args, **kwargs):
        t = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"func {func.__name__} cost time:{time.perf_counter() - t:.8f} s")
        return result

    async def func_async(*args, **kwargs):
        t = time.perf_counter()
        result = await func(*args, **kwargs)
        print(f"func {func.__name__} cost time:{time.perf_counter() - t:.8f} s")
        return result

    if iscoroutinefunction(func):
        return func_async
    else:
        return fun


class StateAutoController:
    def __init__(self, condition_func, action_func):
        """
        初始化状态控制器
        :param condition_func: 条件函数，返回布尔值
        :param action_func: 执行函数，在条件函数状态发生变化时调用
        """
        self.condition_func = condition_func
        self.action_func = action_func
        self.previous_state = self.condition_func()

    def check_and_execute(self):
        """
        检测条件函数状态是否发生变化，并在变化时执行操作函数
        """
        current_state = self.condition_func()
        if current_state != self.previous_state:
            self.action_func()
            self.previous_state = current_state


def load_config():
    # 加载全局配置文件
    with open('./config.toml', 'r', encoding='utf-8') as global_file:
        global_config = tomlkit.load(global_file)

    # 检查local配置文件是否存在并加载
    if os.path.exists('./local_config.toml'):
        with open('./local_config.toml', 'r', encoding='utf-8') as local_file:
            local_config = tomlkit.load(local_file)

        # 递归合并local配置到全局配置
        def merge_dicts(global_dict, local_dict):
            for key, value in local_dict.items():
                if isinstance(value, dict) and key in global_dict:
                    merge_dicts(global_dict[key], value)
                else:
                    global_dict[key] = value

        merge_dicts(global_config, local_config)

    return global_config
