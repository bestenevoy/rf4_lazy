from enum import Enum, unique


@unique
class State(Enum):
    Unknown = 0

    # Rod State
    NoBait = 20
    Unassembled = 21
    Breakdown = 40
    Ready = 48

    Bite = 666
    HangingBottom = 41

    # Page State
    Home = 1
    Menu = 2


@unique
class Rods(Enum):
    NoRod = 0
    Float = 1
    Spin = 2
    Bottom = 3
