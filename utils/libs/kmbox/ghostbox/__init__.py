import platform
from ctypes import *  # noqa
import pathlib

"""
使用幽灵键鼠需要将屏幕缩放设置为100%
禁止用于腾讯游戏
"""


base_dir = pathlib.Path(__file__).parent

if platform.architecture()[0] == "64bit":
    dll = windll.LoadLibrary(rf"{base_dir}/gbild64.dll")  # noqa
else:
    dll = windll.LoadLibrary(rf"{base_dir}/gbild32.dll")  # noqa
dll.getmodel.restype = c_char_p  # noqa
dll.getserialnumber.restype = c_char_p  # noqa
dll.getproductiondate.restype = c_char_p  # noqa
dll.getfirmwareversion.restype = c_char_p  # noqa
dll.readstring.restype = c_char_p  # noqa
dll.encryptstring.restype = c_char_p  # noqa
dll.decryptstring.restype = c_char_p  # noqa


# 设备操作
def opendevice(index):
    return dll.opendevice(index)


def opendevicebyid(vid, pid):
    return dll.opendevicebyid(vid, pid)


def opendevicebypath(path):
    return dll.opendevicebypath(bytes(path, "utf-8"))


def isconnected():
    return dll.isconnected()


def closedevice():
    return dll.closedevice()


def resetdevice():
    return dll.resetdevice()


# 设备信息
def getmodel():
    return dll.getmodel().decode("utf-8")


def getserialnumber():
    return dll.getserialnumber().decode("utf-8")


def getproductiondate():
    return dll.getproductiondate().decode("utf-8")


def getfirmwareversion():
    return dll.getfirmwareversion().decode("utf-8")


# 键盘操作
def presskeybyname(keyn):
    return dll.presskeybyname(bytes(keyn, "utf-8"))


def presskeybyvalue(keyv):
    return dll.presskeybyvalue(keyv)


def releasekeybyname(keyn):
    return dll.releasekeybyname(bytes(keyn, "utf-8"))


def releasekeybyvalue(keyv):
    return dll.releasekeybyvalue(keyv)


def pressandreleasekeybyname(keyn):
    return dll.pressandreleasekeybyname(bytes(keyn, "utf-8"))


def pressandreleasekeybyvalue(keyv):
    return dll.pressandreleasekeybyvalue(keyv)


def iskeypressedbyname(keyn):
    return dll.iskeypressedbyname(bytes(keyn, "utf-8"))


def iskeypressedbyvalue(keyv):
    return dll.iskeypressedbyvalue(keyv)


def releaseallkey():
    return dll.releaseallkey()


def inputstring(str):
    return dll.inputstring(bytes(str, "utf-8"))


def getcapslock():
    return dll.getcapslock()


def getnumlock():
    return dll.getnumlock()


def setcasesensitive(cs):
    return dll.setcasesensitive(cs)


def setpresskeydelay(maxd, mind):
    return dll.setpresskeydelay(maxd, mind)


def setinputstringintervaltime(maxd, mind):
    return dll.setinputstringintervaltime(maxd, mind)


# 鼠标操作
def pressmousebutton(mbtn):
    return dll.pressmousebutton(mbtn)


def releasemousebutton(mbtn):
    return dll.releasemousebutton(mbtn)


def pressandreleasemousebutton(mbtn):
    return dll.pressandreleasemousebutton(mbtn)


def ismousebuttonpressed(mbtn):
    return dll.ismousebuttonpressed(mbtn)


def releaseallmousebutton():
    return dll.releaseallmousebutton()


def movemouserelative(x, y):
    return dll.movemouserelative(x, y)


def movemouseto(x, y):
    return dll.movemouseto(int(x), int(y))


def movemousewheel(z):
    return dll.movemousewheel(z)


def getmousex():
    return dll.getmousex()


def getmousey():
    return dll.getmousey()


def setmouseposition(x, y):
    return dll.setmouseposition(x, y)


def setpressmousebuttondelay(maxd, mind):
    return dll.setpressmousebuttondelay(maxd, mind)


def setmousemovementdelay(maxd, mind):
    return dll.setmousemovementdelay(maxd, mind)


def setmousemovementspeed(speedvalue):
    return dll.setmousemovementspeed(speedvalue)


def setmousemovementmode(mode):
    return dll.setmousemovementmode(mode)


# 加密狗操作
def initializedongle():
    return dll.initializedongle()


def setreadpassword(writepwd, newpwd):
    return dll.setreadpassword(bytes(writepwd, "utf-8"), bytes(newpwd, "utf-8"))


def setwritepassword(oldpwd, newpwd):
    return dll.setwritepassword(bytes(oldpwd, "utf-8"), bytes(newpwd, "utf-8"))


def readstring(readpwd, addr, count):
    return dll.readstring(bytes(readpwd, "utf-8"), addr, count).decode("utf-8")


def writestring(writepwd, str, addr):
    return dll.writestring(bytes(writepwd, "utf-8"), bytes(str, "utf-8"), addr)


def setcipher(writepwd, cipher):
    return dll.setcipher(bytes(writepwd, "utf-8"), bytes(cipher, "utf-8"))


def encryptstring(str):
    return dll.encryptstring(bytes(str, "utf-8")).decode("utf-8")


def decryptstring(str):
    return dll.decryptstring(bytes(str, "utf-8")).decode("utf-8")
