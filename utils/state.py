from enum import Flag, unique, auto, Enum


@unique
class State(Flag):
    Unknown = auto()

    # Rod State
    NoBait = auto()         # 20
    Unassembled = auto()    # 21
    Breakdown = auto()      # 40
    Ready = auto()          # 48

    WaitBite = auto()       # 600
    Bite = auto()           # 666
    HangingBottom = auto()  # 41

    # Page State
    Home = auto()
    Menu = auto()

    @staticmethod
    def check_is_not_hook(state):
        return state in [State.NoBait, State.Unassembled, State.Breakdown]


@unique
class Rods(Enum):
    NoRod = 0
    Float = 1
    Spin = 2
    Bottom = 3
