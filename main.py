import argparse
import pyautogui
import datetime
import time
import keyboard
import tempfile

from src.rf4 import Rf4Window
from src.window import Window

from utils import load_config
from utils import get_logger


logger = get_logger()
parser = argparse.ArgumentParser(description='这是一个命令行参数示例')

parser.add_argument('-m', '--mode', type=str, help='选择运行模式', default='main', choices=['main', 'fangche', 'shuidi', 'test', 'crop', 'train', 'gather_float_img', 'float_rod'])
parser.add_argument('-c', '--client', type=str, help='选择客户端', default='client', choices=['client', 'steam'])
parser.add_argument('-sys', '--system',  type=str, help='系统', default='win11', choices=['win11', 'win10'])
parser.add_argument('--save_name', type=str, help='截图名称', default='test')
# win11 1920, 1200
args = parser.parse_args()

# hotkey_pause = 'alt+p'
hotkey_stop = 'F2'
hotkey_start = 'F3'
hotkey_screenshot = 'F4'

config = load_config()

rf4_window = Rf4Window(logger, args)


if __name__ == '__main__':
    print("MODE: ", args.mode)

    def change_pause(state):
        print('状态：', '暂停' if rf4_window.is_pause else '运行', '=>', state)
        if state:
            rf4_window.all_stop()
            rf4_window.is_pause = True
        if not state:
            rf4_window.is_pause = False

    def crop_screenshot_to_save():
        screenshot_img_path = rf"./screenshots/{datetime.datetime.now().strftime('ss_rf4_%Y%m%d-%H%M%S.png')}"
        rf4_window.save_screenshot(screenshot_img_path)
        logger.info(f'图片已保存至：{screenshot_img_path}')

    def change_yugan(x):
        # print(dir(x))
        if x.name not in ['0', '1', '2', '3', '4', '5']:
            return
        if x.event_type == 'down':
            print("当前鱼竿：", x.name)
            rf4_window.change_yugan(int(x.name))

    keyboard.add_hotkey(hotkey_stop, change_pause, args=(True,))
    keyboard.add_hotkey(hotkey_start, change_pause, args=(False,))
    match args.mode:
        case 'main':
            keyboard.hook(change_yugan)
            keyboard.add_hotkey(hotkey_screenshot, crop_screenshot_to_save)

            time.sleep(4)
            rf4_window.show_window()
            time.sleep(4)
            rf4_window.while_check_state()

        case 'fangche':
            rf4_window.show_window()
            time.sleep(4)
            while True:
                time.sleep(0.2)
                rf4_window.fangche()

        case 'shuidi':

            rf4_window.show_window()
            time.sleep(4)
            while True:
                time.sleep(0.2)
                rf4_window.shuidi()

        case 'test':
            rf4_window.show_window()
            time.sleep(4)

            time.sleep(1)

        case 'crop':
            print(pyautogui.size())
            rf4_window.show_window()
            time.sleep(1)
            # pyautogui.moveTo(0,0)
            rf4_window.save_screenshot(f'./media/rf4-{args.save_name}.png')
            region = 567, 562, 569, 718
            rf4_window.crop_img(*region, './test2.png')
            # rf4_window.crop_status_200()
            # rf4_window.crop_fish_img()
            # rf4_window.crop_status_400()
            # rf4_window.crop_status_401()
            # rf4_window.crop_status_404()

            # rf4_window._crop_space()
            # rf4_window._crop_backspace()

        case 'train':
            while True:
                time.sleep(0.2)

        case 'float_rod':
            # python main.py -m float_rod
            import pynput
            rf4_window.show_window()
            time.sleep(4)

            def flag_to_false(x, y, button, pressed):
                if not button == pynput.mouse.Button.left:
                    return
                rf4_window.exit_wait_bite = True
                print("退出等待捕鱼", rf4_window.exit_wait_bite)

            listener = pynput.mouse.Listener(on_click=flag_to_false)
            listener.start()

            while True:
                rf4_window.float_rod()

        case 'gather_float_img':
            rf4_window.show_window()
            time.sleep(4)
            import os
            import shutil

            def get_dir_name(tag):
                return "./datasets/" + datetime.datetime.now().strftime('float_%Y%m%d-%H%M%S') + f'_{tag}'

            w = Window()
            match_region = 567, 562, 569, 718
            region = (568, 559, 729, 720)
            """
            以快捷键F4开始，以点击鼠标左键结束

            """
            import pynput
            crop_flag = False

            def flag_to_true():
                global crop_flag
                crop_flag = True

            def flag_to_false(x, y, button, pressed):
                if not button == pynput.mouse.Button.left:
                    return
                global crop_flag
                crop_flag = False
            keyboard.add_hotkey(hotkey_screenshot, flag_to_true)
            listener = pynput.mouse.Listener(on_click=flag_to_false)
            listener.start()
            with tempfile.TemporaryDirectory(dir='./') as tempdir:
                count = 0
                while True:
                    if not crop_flag and count == 0:
                        time.sleep(1)
                        continue
                    if crop_flag:
                        """检测到四个点都存在，那么截图存取
                        所有都存在当前文件夹

                        如果有两个不存在
                            1. 如果没检测到有鱼，那么整理当前文件夹，并对此打标签为0
                            2. 检测到有鱼，对此打标签，为1
                        """
                        rf4_window.crop_img(*region, save_path=f'./{tempdir}/{count}.png')
                        time.sleep(0.1)
                        count += 1
                        continue
                    if count < 9:
                        """删除文件"""
                        filelist = os.listdir(tempdir)
                        for file in filelist:
                            os.remove(os.path.join(tempdir, file))
                        count = 0
                        continue
                    time.sleep(0.9)
                    is_hook, _ = rf4_window.detect_fish_on_hook()
                    print(is_hook)
                    if is_hook:
                        """检测到有鱼"""
                        path = get_dir_name(1)
                    else:
                        """检测到没鱼"""
                        path = get_dir_name(0)

                    os.mkdir(path)
                    filelist = os.listdir(tempdir)      # 列出该目录下的所有文件,listdir返回的文件列表是不包含路径的。
                    # print(filelist)
                    for file in filelist:
                        src = os.path.join(tempdir, file)
                        dst = os.path.join(path, file)
                        shutil.move(src, dst)
                    count = 0
        case _:
            pass
