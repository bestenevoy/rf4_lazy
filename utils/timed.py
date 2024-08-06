import threading
import time


class TimedStateController:
    def __init__(self, interval_seconds, function, condition_func=None):
        """
        初始化定时状态控制器
        Args:
            interval_seconds: 定时执行的间隔时间（秒）
            function: 定时执行的函数
            condition_func: 可选，条件函数，返回布尔值
        """
        self.interval = interval_seconds
        self.function = function
        self.condition_func = condition_func
        self.previous_state = self.condition_func() if self.condition_func else None
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True  # 设置为守护线程，主线程退出时该线程自动退出
        self.next_time = time.time() + self.interval
        self.thread.start()

    def _run(self):
        while True:
            current_time = time.time()
            if current_time >= self.next_time:
                if self.condition_func:
                    self.check_and_execute()
                else:
                    self.function()
                self.next_time = current_time + self.interval
            time.sleep(1)  # 每秒检查一次

    def check_and_execute(self):
        """
        检测条件函数状态是否发生变化，并在变化时执行操作函数
        """
        current_state = self.condition_func()
        if current_state != self.previous_state:
            self.function()
            self.previous_state = current_state
