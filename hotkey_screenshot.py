import keyboard

import time

keyboard.add_hotkey('alt+shift+s', print, args=('triggered', 'hotkey'))


# Block forever, like `while True`.
# keyboard.wait()
while True:
    time.sleep(0.5)
