import win32gui
import win32con
import pyautogui
from utils import get_abs_pos, random_delay_ms, MouseShake, get_logger, cost_time
from utils import debounce as rf4_debounce
from utils.rf4_mem import Rf4Process
import time
from utils.rf4_auto import MouseControl, KeybordControl
import platform
from ctypes import windll
from ctypes.wintypes import RECT, HWND
import time
from utils.state import State, Rods
from src.ai import FloatRodDetect
from utils import load_config
config = load_config()
SetWindowPos = windll.user32.SetWindowPos
GetClientRect = windll.user32.GetClientRect
GetWindowRect = windll.user32.GetWindowRect
EnableWindow = windll.user32.EnableWindow

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0X0002
SWP_NOZORDER = 0x0004



os_name = platform.platform()
_system = 'win11' if os_name.startswith('Windows-11') else 'win10'
pyautogui.PAUSE = 0.1


class Window(object):

    WINDOW_NAME = "Russian Fishing 4"
    CLASS_NAME = "UnityWndClass"

    def __init__(self, logger=None):
        self.logger = logger if logger else get_logger(self.WINDOW_NAME)


        self.hwnd = self._get_hwnd()
        self.left = 0
        self.top = 0
        self.right = 0
        self.bottom = 0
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
        
        self.mouse_shake = MouseShake()
        
        if self.left == 0 and self.bottom == 0:
            self.get_window()
            self.logger.info(f"窗口位置:{self.left}, {self.top}, {self.right}, {self.bottom}")

    def get_window(self):
        try:
            #获取后台窗口的句柄，注意后台窗口不能最小化
            if self.hwnd is None: self._get_hwnd()  # NoQA
            # hwnd = win32gui.FindWindow("UnityWndClass",'Russian Fishing 4') #窗口的类名可以用Visual Studio的SPY++工具获取 <UnityWndClass>
            #获取句柄窗口的大小信息
            self.left, self.top, self.right, self.bottom = win32gui.GetWindowRect(self.hwnd)
            return self.left, self.top, self.right, self.bottom
        except Exception as e:
            self.logger.info(f"请先打开游戏:{e}")
            if "无效的窗口句柄" in str(e):
                pyautogui.alert(text="请先打开游戏",title="消息提示")
                self.logger.info("程序结束2")
                exit(0)

    def region(self):
        return self.left, self.top, self.right, self.bottom

    def _get_hwnd(self):
        # UnityWndClass 也可以为 None
        self.hwnd = win32gui.FindWindow(self.CLASS_NAME, self.WINDOW_NAME) #窗口的类名可以用Visual Studio的SPY++工具获取
        
    def parse_abs_pos(self, rel_pos):
        """从窗口相对坐标解析到屏幕绝对位置"""
        return get_abs_pos(rel_pos, (self.left, self.top))
    
    def _screenshot(self):
        return self._crop_region_by_abs(self.left, self.top, self.right-self.left, self.bottom-self.top)
    
    def save_screenshot(self, path):
        self._screenshot().save(path)

    def show_window(self):
        """显示窗口"""
        win32gui.ShowWindow(self.hwnd, win32con.SW_SHOW)
        win32gui.SetForegroundWindow(self.hwnd)

    def _crop_region_by_abs(self, left, top, width, height):
        """截取屏幕上的部分区域"""
        return pyautogui.screenshot(region=(left, top, width, height))

    def crop_img(self, x1, y1, x2, y2, save_path):
        """
        args:
            x1, y1: 相对rf4窗口的起始位置
            x2, y2: 相对rf4窗口的结束位置
        """
        img = self._crop_region_by_abs(*self.parse_abs_pos((x1, y1)), x2-x1, y2-y1)
        img.save(save_path)
        return img

    # @cost_time
    def locate_img(self, img, region=None, grayscale=True, confidence=0.9):
        """
        args:
            region: (x1, y1, x2, y2)
        """
        def _parse_region(region):
            if region is None:
                return None
            (x1, y1, x2, y2) = region
            width = x2-x1
            height = y2-y1
            x, y=self.parse_abs_pos((x1, y1))
            return (x, y, width, height)
        try:
            return pyautogui.locateOnScreen(img, confidence=confidence, region=_parse_region(region), grayscale=grayscale)
        except pyautogui.ImageNotFoundException:
            return None

    def check_pos_color(self, rel_pos, color):
        abs_p = self.parse_abs_pos(rel_pos)
        return pyautogui.pixelMatchesColor(*abs_p, color, tolerance=5)


    def move_window(self, x: int, y: int):
        """移动窗口到坐标(x, y)

        Args:
            handle (HWND): 窗口句柄
            x (int): 横坐标
            y (int): 纵坐标
        """
        hwnd = self.hwnd
        SetWindowPos(hwnd, 0, x, y, 0, 0, SWP_NOSIZE | SWP_NOZORDER)



class Rf4Window10Patch(object):

    state_fish_region = (377, 731, 417,771)
    state_fish_img = './media/fish.png'
    def crop_ready(self):
        self.crop_img(380, 746, 541, 764, './media/status_0.png')


    def check_status_ready(self):
        """钓具已经准备好了"""
        return self.locate_img('./media/ready.png',region=(380, 746, 541, 764), confidence=0.9)

    def check_at_home(self):
        return self.locate_img('./media/zh-CN/home.png', confidence=0.9)

    def _check_status_200(self):
        """钓具已经准备好了"""
        return self.locate_img('./media/ready.png',region=(380, 746, 541, 764), confidence=0.9)

    def crop_status_400(self):
        """鱼饵未设定"""
        self.crop_img(380, 748, 455, 764, './media/status_400.png')

    def crop_status_401(self):
        """设备未组装"""
        self.crop_img(380, 748, 455, 764, './media/status_401.png')

    def _check_status_400(self):
        """鱼饵未设定"""
        xy = self.locate_img('./media/status_400.png',region=(380, 748, 455, 764), confidence=0.6)
        if xy:
            return True
        return False

    def _check_status_401(self):
        """设备未组装"""
        xy = self.locate_img('./media/status_401.png',region=(380, 748, 455, 764), confidence=0.6)
        if xy:
            return True
        return False
    

    def crop_status_404(self):
        """鱼饵未设定"""
        self.crop_img(380, 732, 455, 764, './media/status_404.png')


    def _check_status_404(self):
        """鱼饵未设定, 钓组未准备"""
        xy = self.locate_img('./media/status_404.png',region=(380, 732, 455, 764), confidence=0.6)
        if xy:
            return True
        return False

    def _crop_space(self):
        self.crop_img(482, 696, 556, 742, './media/is_need_space.png')


    def _crop_backspace(self):
        self.crop_img(724, 696, 832, 742, './media/is_need_backspace.png')


    def _check_space(self):
        return self.locate_img('./media/is_need_space.png',region=(482, 696, 556, 742), confidence=0.6)


    def _check_backspace(self):
        return self.locate_img('./media/is_need_backspace.png',region=(724, 696, 832, 742), confidence=0.6)


class Rf4Window11Patch(object):

    state_fish_region = (367, 691, 408, 735)
    state_fish_img = './media/win11/fish.png'

    state_200 = (370,706,532,728)
    state_200_img = './media/win11/status_200.png'

    state_400 = (370, 708, 446, 728)
    state_400_img = './media/win11/status_400.png'

    state_401 = state_400
    state_401_img = './media/win11/status_401.png'

    state_404 = (370, 690, 446, 728)
    state_404_img = './media/win11/status_404.png'

    state_space = (472, 656, 547, 706)
    state_space_img = './media/win11/is_need_space.png'

    state_backspace = (714, 656, 823, 706)
    state_backspace_img = './media/win11/is_need_backspace.png'


    def crop_status_200(self):
        
        self.crop_img(*self.state_200, self.state_200_img)

    def _check_status_200(self):
        """钓具已经准备好了"""
        region = lambda r: (r[0]  - 10, r[1]  - 10, r[2]  + 10, r[3]  + 10)
        xy = self.locate_img(self.state_200_img, region=region(self.state_200), confidence=0.9)
        if xy:
            return True
        return False

    def crop_status_400(self):
        """鱼饵未设定"""
        self.crop_img(*self.state_400, self.state_400_img)

    def crop_status_401(self):
        """设备未组装"""
        self.crop_img(*self.state_400, self.state_401_img)

    def _check_status_400(self):
        """鱼饵未设定"""
        return self.locate_img(self.state_400_img,region=self.state_400, confidence=0.6)


    def _check_status_401(self):
        """设备未组装"""
        return self.locate_img(self.state_401_img, region=self.state_401, confidence=0.6)


    def crop_status_404(self):
        """鱼饵未设定"""
        self.crop_img(*self.state_404, self.state_404_img)


    def _check_status_404(self):
        """鱼饵未设定, 钓组未准备"""
        return self.locate_img(self.state_404_img,region=self.state_404, confidence=0.6)

    def _crop_space(self):
        self.crop_img(*self.state_space, self.state_space_img)

    def _crop_backspace(self):
        self.crop_img(*self.state_backspace, self.state_backspace_img)

    def _check_space(self):
        _regoin = self.state_space[0]  - 100, self.state_space[1]  - 100, self.state_space[2]  + 100,self.state_space[3]  + 100 
        return self.locate_img(self.state_space_img, region=_regoin, confidence=0.6)

    def _check_backspace(self):
        return self.locate_img(self.state_backspace_img, region=self.state_backspace, confidence=0.6)

# if _system == 'win11':
#     Rf4WindowPatch = Rf4Window11Patch
# else:
#     Rf4WindowPatch = Rf4Window10Patch

class Rf4Window(Window, Rf4Window10Patch):

    # WINDOW_NAME = "DeepL"
    # CLASS_NAME = None
    STATUS = -999  # 0: 已准备好, 999: 鱼上钩
    STEAM_LOGIN_REL_POSITION = 544, 683, 210+544, 44+683
    STEAM_LOGIN_IMG = './media/steam_login.png'
    
    pymemPROCESS_NAME = "rf4_x64.exe"
    pymemModuleGameAssembly = 'GameAssembly.dll'


    def __init__(self, logger, args):
        super().__init__(logger)
        self.ganzi_status_offsets = [0x2CA83B0, 0xB8, 0x0, 0x10, 0x40, 0x1F8, 0x20, 0xC8, 0x90, 0xF0, 0xF0, 0x18]
        self.mem = Rf4Process(self.pymemPROCESS_NAME) if args.client == 'steam' else None
        self.args = args
        self.is_pause = False
        self.power_percent = 0

        self.yugan_number = 0
        
        self.float_detect = FloatRodDetect(rf4_window=self, model_path=config['game']['float_model_path'])
        self.time_point = 0
        self.state = State.Unknown
        self.exit_wait_bite = False

        
        def __spin_line_shift(tag='fangche'):
            """pull line 加速"""
            if not self.keyboard_shift.is_press:
                self.logger.info(f"<加速拉鱼{tag}> 当前力度：{self.power_percent}")
            self.keyboard_shift.down()

        self._spin_line_shift, self._spin_line_shift_cancel = rf4_debounce(__spin_line_shift)


    def pull_line_shift(self, tag=''):
        return self._spin_line_shift(tag)

    def stop_pull_line_shift(self, tag=''):
        """纺车线减速"""
        if self.keyboard_shift.is_press:
            self._spin_line_shift_cancel()
            if tag: self.logger.info(f"<停止加速{tag}> 当前力度：{self.power_percent}")
        self.keyboard_shift.up()


    def steam_login(self):
        STEAM_LOGIN_REL_POSITION = (544, 683) , 210, 44
        login_xy = self.locate_img(self.STEAM_LOGIN_IMG, STEAM_LOGIN_REL_POSITION)

        if login_xy:
            center = pyautogui.center(login_xy)
            pyautogui.click(center)
            self.logger.info("登录成功")
            return
        self.logger.info("未找到登录按钮, 登录失败")


    def change_status(self, status):
        if self.STATUS != status:
            self.STATUS = status
            return True
        return False


    def crop_fish_img(self):
        self.crop_img(*self.state_fish_region, self.state_fish_img)


    def detect_fish_on_hook(self):
        xy=self.locate_img(self.state_fish_img, self.state_fish_region, confidence=0.7)
        if xy:
            return True, self.change_status(666)
        return False, False

    def check_is_need_kaideng(self):
        # 根据时间判断是否需要开灯
        pass

    def update_body_power(self):
        """检测体力"""
        pass

    def update_hunger_degree(self):
        """检测饥饿程度"""
        pass

    def _get_rf4_status_steam(self):
        try:
            v = self.mem.read_value_by_multi_pointer(self.mem.module_addr(self.pymemModuleGameAssembly), self.ganzi_status_offsets)
            return v
        except Exception as e:
            self.logger.error(e)
            if self.change_status(-1):
                self.logger.info("无鱼竿状态")
            return -999

    def _get_rf4_status_client(self):
        if self._check_status_200():
            return 48
        if self._check_status_404():
            return 40
        if self._check_status_401():
            return 20
        if self._check_status_400():
            return 20
        return 0

    def pull_line(self):
        """轻收线"""
        self.left_mouse_ctrl.down()

    def stop_pull_line(self):
        """停止收线"""
        self.left_mouse_ctrl.up()

    def pull_line_right(self):
        if not self.right_mouse_ctrl.is_press:
            self.logger.info('鱼儿上钩了')
        self.right_mouse_ctrl.down()

    def stop_pull_line_right(self):
        if self.right_mouse_ctrl.is_press and (self.STATUS != 666 or self.state != State.Bite):
            self.logger.info('>?鱼儿脱勾了')
        self.right_mouse_ctrl.up()

    def all_stop(self, tag='', log=True):
        """停止所有"""
        if log:
            self.logger.info(f"<停止所有{tag}>")
        self.stop_pull_line()
        self.stop_pull_line_right()
        self.stop_pull_line_shift(tag='')

    def check_pull_line_is_need_shift(self, state=None):
        if not state:
            state = 666
        if self.STATUS != state:
            return self.stop_pull_line_shift(tag='auto')

        if self.power_percent < 70:
            return self.pull_line_shift(tag="auto")

        self.stop_pull_line_shift(tag='auto')


    def place_fangche(self):
        # 大力抛竿
        self.logger.info("放置手竿")
        self.keyboard_x.down()
        self.keyboard_shift.down(delay=random_delay_ms(100,1000))
        # pydirectinput.moveRel(xOffset=0, yOffset=int(120 * 0.1), relative=True)
        time.sleep(random_delay_ms(100,1500)/1000)  # 模拟鼠标力度
        self.keyboard_shift.up()
        self.keyboard_x.up()
        # self.left_mouse_ctrl.up()
        time.sleep(3)  # 等待出完线
        self.logger.info("放杆完成")


    def try_ruhu(self, callback=None, fail_call=None):
        if self.state != State.Bite:
            if not self.STATUS == 666:
                # print("状态不对，入户失败")
                return 

        if self._check_space():
            time.sleep(0.5)
            self.stop_pull_line()
            self.logger.info("鱼已入户")
            self.keyboard_space.press()
            time.sleep(0.5)
            self.to_state(State.Home)
            if callback: callback()
        else:
            if fail_call:
                fail_call()
        self.logger.info("不需要入户")


    def to_space_and_backspace_state(self):
        """进入到入户或者释放状态"""
        while True:
            return


    def to_pull_fish_state(self):
        while True:
            return


    def to_hook_fish_state(self):
        """进入到鱼上钩状态"""
        while True:
            return

    def to_place_yugan(self):
        while True:
            return

    def place_spin_rod(self):
        pass

    def place_bottom_rod(self):
        pass


    def fangche(self):
        """纺车杆状态
        """
        if self.is_pause:
            self.all_stop(tag='', log=False)
            return
        # v = self._get_rf4_status_steam()
        v = self._get_rf4_status_client() if self.args.client == 'client' else self._get_rf4_status_steam()
        # self.keyboard_x.while_check()
        # self.keyboard_shift.while_check()
        self.left_mouse_ctrl.while_check()
        if self.left_mouse_ctrl.is_press:
            print("当前识别的状态", v)
        # self.right_mouse_ctrl.while_check()
        # self.keyboard_b.down()
        if v == -999:
            return


        if v == 20:
            # 杆子未组装，或者鱼饵未装备
            self.all_stop(tag='status=>20 (400)')
            self.try_ruhu(callback=self.place_fangche)
            if self.change_status(400):
                self.logger.info("鱼竿未就绪")
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 40:
            # 杆子未组装，鱼饵未装备
            if self.change_status(401):
                self.all_stop(tag=40)
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True
        
        if v == 48:
            self.all_stop(tag='status=>48 (200)')
            self.try_ruhu()
            if self.change_status(200):
                self.logger.info("杆子已就绪")
                self.place_fangche()
                # self._纺车收线()
            return
        # print(self.STATUS)
        if self.STATUS == 666:
            self.eval_force()
            self.pull_line_right()
            self.check_pull_line_is_need_shift()
            print(" "*40, end='\r')
            print("当前力度：", self.power_percent, end='\r')
        else:
            self.stop_pull_line_right()


        if self.STATUS == 0 or self.STATUS == 666:
            """持续检测是否上鱼"""
            on_status, is_change = self.detect_fish_on_hook()
            # print('detect_fish_on_hook', on_status, is_change)
            if on_status:
                self.eval_force()
                self.pull_line_right()
                self.check_pull_line_is_need_shift()
                # print("当前力度：", self.power_percent)
                print(" "*40, end='\r')
                print("当前力度：", self.power_percent, end='\r')
                if is_change: self.logger.info("手竿已上鱼") # NoQA
                return True
            self.stop_pull_line_right()
            self.stop_pull_line_shift(tag=2)


        if v == 0:
            """ 放最后一个 
            什么都没检测到
            """
            self.stop_pull_line_right()
            self.stop_pull_line_shift(tag=3)
            self.try_ruhu(callback=self.place_fangche)
            time.sleep(1)
            if self.change_status(0):
                self.logger.info("继续收线中，等待鱼儿上钩")
            self.pull_line()
            return True

        return False


    # 评估力度
    def eval_force(self):
        
        if self.STATUS != 666:
            self.power_percent = 0
            return

        f_1_c = 200,214,63
        m_2_c = 232,187,0
        l_3_c = (206, 56, 21) #ce3815

        if _system == 'win10':
            width = 900 - 648
            # 三种个阶段，三种颜色

            # 阶段3 849-900
            for i in range(900, 849, -5):
                if self.check_pos_color((i, 778), l_3_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

            # 阶段2 781-849
            for i in range(849, 781, -5):
                if self.check_pos_color((i, 778), m_2_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

            # 阶段1 648-781
            for i in range(781, 648, -5):
                if self.check_pos_color((i, 778), f_1_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

        if _system == 'win11':
            """-10, -40, -9, -36"""
            width = 900 - 648

            # 阶段3 849-900
            for i in range(890, 839, -5):
                if self.check_pos_color((i, 742), l_3_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

            # 阶段2 781-849
            for i in range(839, 771, -5):
                if self.check_pos_color((i, 742), m_2_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

            # 阶段1 648-781
            for i in range(771, 638, -5):
                if self.check_pos_color((i, 742), f_1_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

    def shuidi(self, next_yugan=0):
        """检查鱼竿状态, 水底杆"""

        if self.is_pause:
            self.all_stop(tag='', log=False)
            return
        # v = self._get_rf4_status_steam()
        v = self._get_rf4_status_client() if self.args.client == 'client' else self._get_rf4_status_steam()


        def place_yugan():
            # 放置手竿
            self.logger.info("放置手竿")
            # x, y = pyautogui.position()
            # pyautogui.mouseDown(x, y, button='left')
            self.left_mouse_ctrl.down()
            # pydirectinput.moveRel(xOffset=0, yOffset=120 * 1, relative=True)
            time.sleep(1)  # 模拟鼠标力度
            self.left_mouse_ctrl.up()
            time.sleep(3)  # 等待出完线
            self.keyboard_x.press()
            self.keyboard_0.press()
            if next_yugan == 0: pass
            elif next_yugan == 1:
                self.yugan_number = 1
                self.keyboard_1.press()

        def check_is_need_replace():
            self.stop_pull_line()
            self.keyboard_0.press()
            if next_yugan == 0: pass
            elif next_yugan == 1:
                self.yugan_number = 1
                self.keyboard_1.press()

        if v == 20:
            # 杆子未组装，或者鱼饵未装备
            self.all_stop(tag='status=>20 (400)')
            self.try_ruhu()
            if self.change_status(400):
                self.logger.info("鱼竿未就绪")
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True


        if v == 40:
            # 杆子未组装，鱼饵未装备
            if self.change_status(401):
                self.all_stop(tag='status=>40 (401)')
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 48:
            self.all_stop(tag='status=>48 (200)')
            self.try_ruhu()
            if self.change_status(200):
                place_yugan()
                self.logger.info("杆子已就绪")
            return
        # print('STATE', self.STATUS, 'NOW', v)

        if self.STATUS == 666:
            self.eval_force()
            self.pull_line()   # 水底上鱼就收线，然后重新抛竿
            self.pull_line_right()
            self.check_pull_line_is_need_shift()

        else:
            self.stop_pull_line_right()
            self.stop_pull_line_shift()

        if self.STATUS == 0 or self.STATUS == 666:
            on_status, is_change = self.detect_fish_on_hook()
            # print('detect_fish_on_hook', on_status, is_change)
            if on_status:
                self.eval_force()
                self.pull_line()
                self.pull_line_right()
                self.check_pull_line_is_need_shift()
                # print("当前力度：", self.power_percent)
                if is_change: self.logger.info("手竿已上鱼") # NoQA
                return True
            # print("当前没有上鱼")

        if v == 0:
            """ 放最后一个 """
            self.stop_pull_line_right()
            self.stop_pull_line_shift()
            self.try_ruhu(callback=place_yugan, fail_call=check_is_need_replace)

            if self.change_status(0):
                self.logger.info("无鱼竿状态")
            return True

        return False


    def get_rf4_status_client(self):
        if self._check_status_200():
            return State.Ready
        if self._check_status_404():
            return State.Breakdown
        if self._check_status_401():
            return State.Unassembled
        if self._check_status_400():
            return State.NoBait
        if self.check_at_home():
            return State.Home
        return State.Unknown

    def place_float_rod(self):
        # 放置手竿
        self.logger.info("放置手竿")
        # x, y = pyautogui.position()
        # pyautogui.mouseDown(x, y, button='left')
        self.left_mouse_ctrl.down()
        # pydirectinput.moveRel(xOffset=0, yOffset=120 * 1, relative=True)
        time.sleep(1)  # 模拟鼠标力度
        self.left_mouse_ctrl.up()
        time.sleep(3)  # 等待出完线
        self.to_state(State.WaitBite)

    def stop_all(self):
        self.all_stop()

    def is_fish_on_hook(self):
        return self.locate_img(self.state_fish_img, self.state_fish_region, confidence=0.7)

    def to_state(self, state: State):
        if state == self.state: 
            return False
        self.state = state
        self.logger.info(f"状态转移=>{self.state}")
        return True

    def float_rod(self, temp='./temp'):
        """检查鱼竿状态, 水底杆"""

        if self.is_pause:
            self.all_stop(tag='', log=False)
            time.sleep(1)
            return

        state = self.state
        if state in State.Unknown | State.Home:
            state = self.get_rf4_status_client()
        self.float_detect.reset_state()
        match state:
            case State.Unassembled:
                # 杆子未组装，或者鱼饵未装备
                self.all_stop(tag=f'status=>{State.Unassembled.name}')
                # self.try_ruhu()
                if self.to_state(State.Unassembled):
                    self.logger.info("鱼竿未就绪")
                    self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                    exit(0)

            case State.NoBait:
                # 杆子未组装，或者鱼饵未装备
                self.all_stop(tag=f'status=>{State.Unassembled.name}')
                # self.try_ruhu()
                if self.to_state(State.NoBait):
                    self.logger.info("鱼饵未就绪")
                    self.logger.info("鱼饵未就绪，退出脚本模式")
                    exit(0)

            case State.Breakdown:
                # 杆子未组装，鱼饵未装备
                if self.to_state(State.Breakdown):
                    self.all_stop(tag=f'status=>{State.Breakdown}')
                    self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                    exit(0)

            case State.Ready:
                self.all_stop(tag=f'status=>{State.Ready}')
                # self.try_ruhu()
                self.logger.info("杆子已就绪")
                self.place_float_rod()
                self.exit_wait_bite = False

            case State.Home:
                """检测在等待中时
                """
                self.stop_all()
                # self.try_ruhu(callback=self.place_float_rod)
                if self.change_status(State.Home):
                    self.logger.info("无鱼竿状态")
                return True

            case State.WaitBite:
                # if self.exit_wait_bite:
                #     self.to_state(State.Home)
                #     return
                print('State.WaitBite')
                import os
                import shutil
                count = 0
                region = (568,559,729,720)
                ai_is_hook = False
                print("imgs", len(self.float_detect.float_data.image_list))
                while not ai_is_hook and not self.exit_wait_bite:
                    # print('截图间隔', time.time() - self.time_point)
                    img = self.crop_img(*region, save_path=f'./{temp}/{count}.png')
                    self.time_point = time.time()
                    ai_is_hook = self.float_detect.is_hook(img)
                    time.sleep(0.09)
                    if ai_is_hook: print('ai_is_hook', ai_is_hook)
                    count += 1
                self.exit_wait_bite = False
                self.float_detect.reset_state()
                if count < 4:
                    """删除文件"""
                    filelist = os.listdir(temp) 
                    for file in filelist:
                        os.remove(os.path.join(temp, file))
                    count = 0
                if ai_is_hook:
                    print('pull_line', ai_is_hook)
                    self.pull_line()
                    self.pull_line_right()
                time.sleep(1.5)
                is_hook = self.is_fish_on_hook()
                # 提杆
                if count > 0:
                    if is_hook:
                        """检测到有鱼"""
                        path = get_dir_name(1)
                    else:
                        """检测到没鱼"""
                        path = get_dir_name(0)
                    os.mkdir(path)
                    filelist = os.listdir(temp)      #列出该目录下的所有文件,listdir返回的文件列表是不包含路径的。
                    # print(filelist)
                    for file in filelist:
                        src = os.path.join(temp, file)
                        dst = os.path.join(path, file)
                        shutil.move(src, dst)

                # 只能转移到 Bite
                if is_hook:
                    is_change = self.to_state(State.Bite)
                    self.eval_force()
                    self.pull_line()   # 水底上鱼就收线，然后重新抛竿
                    self.pull_line_right()
                    self.check_pull_line_is_need_shift()
                    if is_change: self.logger.info("手竿已上鱼") # NoQA
                    return
                else:
                    _state = self.get_rf4_status_client()
                    while _state != state.Ready:
                        _state = self.get_rf4_status_client()
                        print('check_status_ready', _state)
                        self.stop_pull_line_right()
                        time.sleep(1)
                    self.to_state(State.Ready)
                    self.stop_all()
                    return

            case State.Bite:
                on_status = self.is_fish_on_hook()
                if not on_status:
                    time.sleep(1)
                    self.stop_all()
                    at_home = self.check_at_home()

                    if at_home:
                        # 浮子杆重新抛竿
                        _state = self.get_rf4_status_client()
                        while _state not in State.Ready | State.Breakdown | State.NoBait | State.Unassembled:
                            self.pull_line()
                            _state = self.get_rf4_status_client()
                        self.to_state(_state)
                        self.stop_all()
                    else:
                        while self.state != State.Home:
                            self.try_ruhu()
                            time.sleep(1)
                    return

                self.eval_force()
                self.check_pull_line_is_need_shift()
            case _:
                self.logger.error(state)


    def while_check_state(self):
        while True:
            """
            yugan_number 0 空置
            yugan_number 1 是纺车杆
            yugan_number 2 是水底杆
            yugan_number 3 是水底杆
            yugan_number 4 是水底杆
            yugan_number 5 是铲子

            """
            time.sleep(0.2)
            if self.yugan_number == 0: 
                continue
            elif self.yugan_number == 1:
                self.fangche()
            elif self.yugan_number == 2: 
                self.shuidi(next_yugan=1)
            elif self.yugan_number == 3: 
                self.shuidi(next_yugan=1)
            else:
                pass

            # if self.yugan_number == 4: return self.shuidi()


    def change_yugan(self, num:int):
        time.sleep(0.1)
        self.all_stop()
        self.yugan_number = num
        self.STATUS = -999


import datetime


def get_dir_name(tag):
    return "./datasets/" + datetime.datetime.now().strftime('float_%Y%m%d-%H%M%S') + f'_{tag}'
