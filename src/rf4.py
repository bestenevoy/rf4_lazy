import pyautogui
from utils import random_delay_ms, MouseShake, random_sleep
from utils import debounce as rf4_debounce
from utils.memkit import Process as Rf4Process
import time
import platform
from ctypes import windll
from utils.state import State
from src.ai import FloatRodDetect
from src.window import Window as BaseWindow
from src.controller import Controller
from utils import load_config
import os
import shutil
import datetime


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


class Window(BaseWindow, Controller):

    WINDOW_NAME = "Russian Fishing 4"
    CLASS_NAME = "UnityWndClass"

    def __init__(self, logger=None):
        BaseWindow.__init__(self, logger)
        Controller.__init__(self)

        self.mouse_shake = MouseShake()


class Rf4Window10Patch(object):

    state_fish_region = (377, 731, 417, 771)
    state_fish_img = './media/fish.png'

    def crop_ready(self):
        self.crop_img(380, 746, 541, 764, './media/status_0.png')

    def check_status_ready(self):
        """钓具已经准备好了"""
        return self.locate_img('./media/ready.png', region=(380, 746, 541, 764), confidence=0.9)

    def check_at_home(self):
        return self.locate_img('./media/zh-CN/home.png', confidence=0.9)

    def _check_status_200(self):
        """钓具已经准备好了"""
        return self.locate_img('./media/ready.png', region=(380, 746, 541, 764), confidence=0.9)

    def crop_status_400(self):
        """鱼饵未设定"""
        self.crop_img(380, 748, 455, 764, './media/status_400.png')

    def crop_status_401(self):
        """设备未组装"""
        self.crop_img(380, 748, 455, 764, './media/status_401.png')

    def _check_status_400(self):
        """鱼饵未设定"""
        return self.locate_img('./media/status_400.png', region=(380, 748, 455, 764), confidence=0.6)

    def _check_status_401(self):
        """设备未组装"""
        return self.locate_img('./media/status_401.png', region=(380, 748, 455, 764), confidence=0.6)

    def crop_status_404(self):
        """鱼饵未设定"""
        self.crop_img(380, 732, 455, 764, './media/status_404.png')

    def _check_status_404(self):
        """鱼饵未设定, 钓组未准备"""
        return self.locate_img('./media/status_404.png', region=(380, 732, 455, 764), confidence=0.6)

    def _crop_space(self):
        self.crop_img(482, 696, 556, 742, './media/is_need_space.png')

    def _crop_backspace(self):
        self.crop_img(724, 696, 832, 742, './media/is_need_backspace.png')

    def _check_space(self):
        return self.locate_img('./media/zh-CN/space.png', region=(482, 696, 556, 742), confidence=0.6)

    def _check_backspace(self):
        return self.locate_img('./media/is_need_backspace.png', region=(724, 696, 832, 742), confidence=0.6)


class Rf4Window11Patch(object):

    state_fish_region = (367, 691, 408, 735)
    state_fish_img = './media/win11/fish.png'

    state_200 = (370, 706, 532, 728)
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

        region = lambda r: (r[0] - 10, r[1] - 10, r[2] + 10, r[3] + 10)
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
        return self.locate_img(self.state_400_img, region=self.state_400, confidence=0.6)

    def _check_status_401(self):
        """设备未组装"""
        return self.locate_img(self.state_401_img, region=self.state_401, confidence=0.6)

    def crop_status_404(self):
        """鱼饵未设定"""
        self.crop_img(*self.state_404, self.state_404_img)

    def _check_status_404(self):
        """鱼饵未设定, 钓组未准备"""
        return self.locate_img(self.state_404_img, region=self.state_404, confidence=0.6)

    def _crop_space(self):
        self.crop_img(*self.state_space, self.state_space_img)

    def _crop_backspace(self):
        self.crop_img(*self.state_backspace, self.state_backspace_img)

    def _check_space(self):
        _regoin = self.state_space[0] - 100, self.state_space[1] - 100, self.state_space[2] + 100, self.state_space[3] + 100
        return self.locate_img(self.state_space_img, region=_regoin, confidence=0.6)

    def _check_backspace(self):
        return self.locate_img(self.state_backspace_img, region=self.state_backspace, confidence=0.6)

# if _system == 'win11':
#     Rf4WindowPatch = Rf4Window11Patch
# else:
#     Rf4WindowPatch = Rf4Window10Patch


class Rf4Window(Window, Rf4Window10Patch):

    STATUS = -999  # 0: 已准备好, 999: 鱼上钩

    def __init__(self, logger, args):
        super().__init__(logger)
        self.ganzi_status_offsets = [0x2CA83B0, 0xB8, 0x0, 0x10, 0x40, 0x1F8, 0x20, 0xC8, 0x90, 0xF0, 0xF0, 0x18]
        self.mem = None
        self.args = args
        self.is_pause = False
        self.power_percent = 0

        self.yugan_number = 0

        self.float_detect = None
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
            if tag:
                self.logger.info(f"<停止加速{tag}> 当前力度：{self.power_percent}")
        self.keyboard_shift.up()

    def steam_login(self):
        STEAM_LOGIN_REL_POSITION = 544, 683, 210+544, 44+683
        login_xy = self.locate_img(f'./media/{config['game']['language']}/steam_login.png', STEAM_LOGIN_REL_POSITION)

        if login_xy:
            center = pyautogui.center(login_xy)
            pyautogui.click(center)
            self.logger.info("Steam 登录成功")
            return
        self.logger.info("未找到登录按钮, 登录失败")

    def change_status(self, status):
        if self.STATUS != status:
            self.STATUS = status
            return True
        return False

    # 评估力度
    def eval_force(self):

        if self.state != State.Bite:
            self.power_percent = 0
            return

        f_1_c = 200, 214, 63
        m_2_c = 232, 187, 0
        l_3_c = (206, 56, 21)  # ce3815

        if _system == 'win10':
            width = 900 - 648
            # 三种个阶段，三种颜色

            # 阶段3 849-900
            for i in range(900, 849, -5):
                if self.match_color((i, 778), l_3_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

            # 阶段2 781-849
            for i in range(849, 781, -5):
                if self.match_color((i, 778), m_2_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

            # 阶段1 648-781
            for i in range(781, 648, -5):
                if self.match_color((i, 778), f_1_c):
                    self.power_percent = int((i - 648) / width * 100)
                    return

        if _system == 'win11':
            """-10, -40, -9, -36"""
            width = 900 - 648

            # 阶段3 849-900
            for i in range(890, 839, -5):
                if self.match_color((i, 742), l_3_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

            # 阶段2 781-849
            for i in range(839, 771, -5):
                if self.match_color((i, 742), m_2_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

            # 阶段1 648-781
            for i in range(771, 638, -5):
                if self.match_color((i, 742), f_1_c):
                    self.power_percent = int((i - 638) / width * 100)
                    return

    def crop_fish_img(self):
        self.crop_img(*self.state_fish_region, self.state_fish_img)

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
        pymemPROCESS_NAME = "rf4_x64.exe"
        pymemModuleGameAssembly = 'GameAssembly.dll'
        if not self.mem:
            self.mem = Rf4Process(pymemPROCESS_NAME)
        try:
            v = self.mem.read_value_by_multi_pointer(self.mem.module_addr(pymemModuleGameAssembly), self.ganzi_status_offsets)
            return v
        except Exception as e:
            self.logger.error(e)
            if self.change_status(-1):
                self.logger.info("无鱼竿状态")
            return -999

    def _get_status(self):
        return self._get_rf4_status_steam() if self.args.client == 'steam' else self._get_rf4_status_client()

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

    def pull_line_while(self):
        self.left_mouse_ctrl.while_check()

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

    def stop_all(self, tag='', log=True):
        """停止所有"""
        if log and tag:
            self.logger.info(f"<停止所有 {tag}>")
        self.stop_pull_line()
        self.stop_pull_line_right()
        self.stop_pull_line_shift(tag='')

    def auto_switch_shift(self):
        self.logger.debug('call => auto_switch_shift')
        if self.state != State.Bite:
            self.logger.debug(f'    => {self.state}')
            return self.stop_pull_line_shift(tag=f'auto[{self.state}]')

        if self.power_percent < 70:
            return self.pull_line_shift(tag="auto")

        self.stop_pull_line_shift(tag='auto')

    def check_pull_line_is_need_shift(self, state=None):
        """delete"""
        if not state:
            state = 666
        if self.STATUS != state:
            return self.stop_pull_line_shift(tag='auto')

        if self.power_percent < 70:
            return self.pull_line_shift(tag="auto")

        self.stop_pull_line_shift(tag='auto')

    def try_ruhu(self, callback=None, fail_call=None):

        if self._check_space():
            time.sleep(0.5)
            self.stop_pull_line()
            self.logger.info("鱼已入户")
            self.keyboard_space.press()
            time.sleep(0.5)
            self.to_state(State.Home)
            if callback:
                callback()
            return
        if fail_call:
            fail_call()
        self.logger.info("不需要入户")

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
        random_sleep(1000, 50)  # 模拟鼠标力度
        self.left_mouse_ctrl.up()
        random_sleep(3000, 200)  # 等待出完线
        self.to_state(State.WaitBite)

    def place_spin_rod(self):
        self.logger.info("place spin rod => start")
        self.keyboard_x.down()
        self.keyboard_shift.down(delay=random_delay_ms(100, 1000))
        # pydirectinput.moveRel(xOffset=0, yOffset=int(120 * 0.1), relative=True)
        random_sleep(1000, 50)  # 模拟鼠标力度
        self.keyboard_shift.up()
        self.keyboard_x.up()
        # self.left_mouse_ctrl.up()
        random_sleep(3000, 200)  # 等待出完线
        self.logger.info("place spin rod => done")
        self.to_state(State.WaitBite)

    def place_bottom_rod(self):
        pass

    def spin_rod(self):
        if self.is_pause:
            self.stop_all(tag='', log=False)
            time.sleep(1)
            return

        state = self.state
        if state in State.Unknown | State.Home:
            state = self.get_rf4_status_client()

        self.pull_line_while()

        match state:
            case State.Unassembled:
                self.to_unassembled()

            case State.NoBait:
                self.to_no_bait()

            case State.Breakdown:
                self.to_rod_breakdown()

            case State.Ready:
                self.stop_all(tag=f'status=>{State.Ready}')
                self.logger.info("Spinning Rod is Ready")
                self.place_spin_rod()
                self.exit_wait_bite = False

            case State.WaitBite | State.Home | State.Unknown:
                self.pull_line()
                is_hook = self.is_fish_on_hook()

                if is_hook:
                    is_change = self.to_state(State.Bite)
                    self.eval_force()
                    self.pull_line()   # 水底上鱼就收线，然后重新抛竿
                    self.pull_line_right()
                    self.auto_switch_shift()
                    if is_change: self.logger.info("Spinning rod is hooking fish!!!!") # NoQA
                else:
                    # 没有上钩，则检查状态
                    _state = self.get_rf4_status_client()
                    if _state == State.Home:
                        self.pull_line()
                        self.to_state(State.WaitBite)
                    else:
                        self.stop_all()
                        self.to_state(_state)

            case State.Bite:
                self.pull_line()
                on_status = self.is_fish_on_hook()
                """鱼上钩"""
                if on_status:
                    # 鱼上钩
                    self.eval_force()
                    self.pull_line_right()
                    self.auto_switch_shift()
                    return

                """鱼脱钩"""
                self.stop_pull_line_right()
                self.stop_pull_line_shift()

                random_sleep(1000, 100)
                at_home = self.check_at_home()
                _state = self.get_rf4_status_client()

                if at_home:
                    # 脱钩 继续拉杆
                    if _state == State.Home:
                        self.logger.debug('脱钩 继续拉杆')
                        self.pull_line()
                        self.to_state(State.WaitBite)
                    else:
                        self.stop_all()
                        self.to_state(_state)
                else:
                    self.stop_all()
                    """不在Home页面，那么进入到上鱼页面，等待入户或者释放"""
                    while _state not in State.Home | State.Ready:  # 检测到处于 Home 界面，则推出循环
                        time.sleep(1)
                        self.logger.info('spin rod 等待入户操作')
                        self.logger.debug(_state)
                        self.try_ruhu()
                        time.sleep(0.15)
                        _state = self.get_rf4_status_client()  # 更新状态
                        self.to_state(_state)
            case _:
                self.logger.info(state)
        # random_sleep(200, 20)

    def fangche(self):
        """纺车杆状态
        """
        if self.is_pause:
            self.stop_all(tag='', log=False)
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
            self.stop_all(tag='status=>20 (400)')
            self.try_ruhu(callback=self.place_spin_rod)
            if self.change_status(400):
                self.logger.info("鱼竿未就绪")
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 40:
            # 杆子未组装，鱼饵未装备
            if self.change_status(401):
                self.stop_all(tag=40)
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 48:
            self.stop_all(tag='status=>48 (200)')
            self.try_ruhu()
            if self.change_status(200):
                self.logger.info("杆子已就绪")
                self.place_spin_rod()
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

        if self.STATUS == 0:
            """持续检测是否上鱼"""
            on_status = self.is_fish_on_hook()
            if on_status:
                self.eval_force()
                self.pull_line_right()
                self.check_pull_line_is_need_shift()
                is_change = self.to_state(State.Bite)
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
            self.try_ruhu(callback=self.place_spin_rod)
            time.sleep(1)
            if self.change_status(0):
                self.logger.info("继续收线中，等待鱼儿上钩")
            self.pull_line()
            return True

        return False

    def shuidi(self, next_yugan=0):
        """检查鱼竿状态, 水底杆"""

        if self.is_pause:
            self.stop_all(tag='', log=False)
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
            if next_yugan == 1:
                self.yugan_number = 1
                self.keyboard_1.press()

        def check_is_need_replace():
            self.stop_pull_line()
            self.keyboard_0.press()
            if next_yugan == 1:
                self.yugan_number = 1
                self.keyboard_1.press()

        if v == 20:
            # 杆子未组装，或者鱼饵未装备
            self.stop_all(tag='status=>20 (400)')
            self.try_ruhu()
            if self.change_status(400):
                self.logger.info("鱼竿未就绪")
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 40:
            # 杆子未组装，鱼饵未装备
            if self.change_status(401):
                self.stop_all(tag='status=>40 (401)')
                self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
                exit(0)
            return True

        if v == 48:
            self.stop_all(tag='status=>48 (200)')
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

    def is_fish_on_hook(self):
        return self.locate_img(self.state_fish_img, self.state_fish_region, confidence=0.7)

    def to_state(self, state: State):
        if state == self.state:
            return False
        self.state = state
        self.logger.info(f"状态转移=>{self.state}")
        return True

    def clear_temp(self, temp):
        filelist = os.listdir(temp)
        for file in filelist:
            os.remove(os.path.join(temp, file))

    def to_unassembled(self):
        """杆子未组装，或者鱼饵未装备"""
        self.stop_all(tag=f'status=>{State.Unassembled.name}')
        self.logger.info("鱼竿未就绪")
        self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
        exit(0)

    def to_no_bait(self):
        """杆子未组装，或者鱼饵未装备"""
        self.stop_all(tag=f'status=>{State.NoBait.name}')
        self.logger.info("鱼饵未就绪，退出脚本模式")
        exit(0)

    def to_rod_breakdown(self):
        """杆子未组装，鱼饵未装备"""
        self.stop_all(tag=f'status=>{State.Breakdown}')
        self.logger.info("杆子未组装，可能已损坏，退出脚本模式")
        exit(0)

    def init_float_rod(self):
        if not self.float_detect:
            self.float_detect = FloatRodDetect(rf4_window=self, model_path=config['game']['float_model_path'])

    def float_rod(self, temp='./temp'):
        """检查鱼竿状态, 水底杆"""
        self.init_float_rod()

        if self.is_pause:
            self.stop_all(tag='', log=False)
            time.sleep(1)
            return

        state = self.state
        if state in State.Unknown | State.Home:
            state = self.get_rf4_status_client()

        self.float_detect.reset_state()
        match state:
            case State.Unassembled:
                self.to_unassembled()

            case State.NoBait:
                self.to_no_bait()

            case State.Breakdown:
                self.to_rod_breakdown()

            case State.Ready:
                self.stop_all(tag=f'status=>{State.Ready}')
                # self.try_ruhu()
                self.logger.info("杆子已就绪")
                self.place_float_rod()
                self.exit_wait_bite = False

            case State.Home:
                """检测在等待中时
                """
                self.stop_all()
                if self.to_state(State.Home):
                    time.sleep(1)
                    self.logger.info("无鱼竿状态")
                return True

            case State.WaitBite:
                self.logger.info('State.WaitBite')

                count = 0
                self.clear_temp(temp)
                region = (568, 559, 729, 720)
                ai_is_hook = False
                while not ai_is_hook and not self.exit_wait_bite:
                    # print('截图间隔', time.time() - self.time_point)
                    # img = self.crop_img(*region, save_path=f'./{temp}/{count}.png')
                    img = self.crop_img(*region)
                    self.time_point = time.time()
                    ai_is_hook = self.float_detect.is_hook(img)
                    time.sleep(0.09)
                    if ai_is_hook: self.logger.info(f'ai_is_hook=>{ai_is_hook}')   # NoQA
                    # count += 1
                self.exit_wait_bite = False
                self.float_detect.reset_state()
                if count < 4:
                    """删除文件"""
                    self.logger.error(f"imgs：{len(self.float_detect.float_data.image_list)}")
                    self.clear_temp(temp)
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
                    filelist = os.listdir(temp)  # 列出该目录下的所有文件,listdir返回的文件列表是不包含路径的。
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
                    self.auto_switch_shift()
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
                    _state = self.get_rf4_status_client()  # 获取最新的状态
                    if at_home:
                        # 浮子杆重新抛竿
                        while _state not in State.Ready | State.Breakdown | State.NoBait | State.Unassembled:
                            self.pull_line()
                            _state = self.get_rf4_status_client()  # 更新状态
                        self.to_state(_state)
                        self.stop_all()
                    else:
                        """不在Home页面，那么进入到上鱼页面，等待入户或者释放"""
                        while _state not in State.Home | State.Ready:
                            self.try_ruhu()
                            time.sleep(1)
                            self.logger('float rod 等待入户操作')
                            _state = self.get_rf4_status_client()  # 更新状态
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

    def change_yugan(self, num: int):
        time.sleep(0.1)
        self.stop_all()
        self.yugan_number = num
        self.STATUS = -999


def get_dir_name(tag):
    return "./datasets/" + datetime.datetime.now().strftime('float_%Y%m%d-%H%M%S') + f'_{tag}'
