import pymem
import pymem.ptypes


def _get_process(process_name):
    return pymem.Pymem(process_name)


def _get_module_base_addr(process, module_name):
    return pymem.process.module_from_name(process.process_handle, module_name).lpBaseOfDll


def _read_pointer(process_handle, address):
    res = pymem.ptypes.RemotePointer(process_handle, address)
    return res.value


# 定义读取多级指针
def _read_multi_pointer(process_handle, base_address, offsets):
    """CE中获取的地址指针

    args:
        offsets: CE中获取的多级指针偏移量
        base_address: 模块基址
    """
    address = base_address
    for offset in offsets:
        offset_addr = offset + address
        address = _read_pointer(process_handle, offset_addr)
    return address


def _read_value_by_multi_pointer(process, base_address, offsets):
    addr = _read_multi_pointer(
        process_handle=process.process_handle,
        base_address=base_address,
        offsets=offsets[:-1])
    return process.read_int(addr+offsets[-1])


class Process(object):
    
    def __init__(self, process_name) -> None:
        self.proc = _get_process(process_name)
        self.modules = {}
        
    def module_addr(self, module_name):
        return _get_module_base_addr(self.proc, module_name)

    def read_value_by_multi_pointer(self, base_address, offsets):
        return _read_value_by_multi_pointer(self.proc, base_address, offsets)


class Rf4Process(Process):
    pass

