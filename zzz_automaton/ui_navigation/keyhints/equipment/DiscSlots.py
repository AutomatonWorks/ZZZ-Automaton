from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from zzz_automaton.screen.Offset import Offset


# The six Drive Disc slots of the agent's disc hexagon plus the W-Engine in its middle, the same on the Equipment tab,
# the disc screen and the W-Engine screen. Discs numbered as the game does: 1 top left, then down the left side and
# up the right side; 7 is the W-Engine. Keys 1-7 click a slot; each cap sits right above the slot's yellow S icon.
class DiscSlots:

    SLOT_1 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_1", {
        Resolution.FHD: [1879, 319, Offset.NONE],
        Resolution.QHD: [2532, 425, Offset.NONE],
    })
    SLOT_2 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_2", {
        Resolution.FHD: [1776, 539, Offset.NONE],
        Resolution.QHD: [2394, 719, Offset.NONE],
    })
    SLOT_3 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_3", {
        Resolution.FHD: [1879, 761, Offset.NONE],
        Resolution.QHD: [2532, 1015, Offset.NONE],
    })
    SLOT_4 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_4", {
        Resolution.FHD: [2198, 761, Offset.NONE],
        Resolution.QHD: [2957, 1015, Offset.NONE],
    })
    SLOT_5 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_5", {
        Resolution.FHD: [2302, 539, Offset.NONE],
        Resolution.QHD: [3096, 719, Offset.NONE],
    })
    SLOT_6 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_6", {
        Resolution.FHD: [2198, 319, Offset.NONE],
        Resolution.QHD: [2957, 425, Offset.NONE],
    })
    # 7 is the W-Engine in the middle.
    SLOT_7 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.SLOT_7", {
        Resolution.FHD: [2039, 536, Offset.NONE],
        Resolution.QHD: [2745, 715, Offset.NONE],
    })

    CAP_1 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_1", {
        Resolution.FHD: [1824, 367, Offset.NONE],
        Resolution.QHD: [2458, 489, Offset.NONE],
    })
    CAP_2 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_2", {
        Resolution.FHD: [1720, 587, Offset.NONE],
        Resolution.QHD: [2320, 783, Offset.NONE],
    })
    CAP_3 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_3", {
        Resolution.FHD: [1824, 809, Offset.NONE],
        Resolution.QHD: [2458, 1079, Offset.NONE],
    })
    CAP_4 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_4", {
        Resolution.FHD: [2142, 809, Offset.NONE],
        Resolution.QHD: [2883, 1079, Offset.NONE],
    })
    CAP_5 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_5", {
        Resolution.FHD: [2246, 587, Offset.NONE],
        Resolution.QHD: [3021, 783, Offset.NONE],
    })
    CAP_6 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_6", {
        Resolution.FHD: [2142, 367, Offset.NONE],
        Resolution.QHD: [2883, 489, Offset.NONE],
    })
    CAP_7 = PixelDef("", Position.R, AspectRatio.U, "DiscSlots.CAP_7", {
        Resolution.FHD: [1983, 643, Offset.NONE],
        Resolution.QHD: [2670, 857, Offset.NONE],
    })

    @classmethod
    def Buttons(cls) -> dict:
        return {"1": cls.SLOT_1, "2": cls.SLOT_2, "3": cls.SLOT_3, "4": cls.SLOT_4, "5": cls.SLOT_5, "6": cls.SLOT_6, "7": cls.SLOT_7}

    @classmethod
    def HintPositions(cls) -> dict:
        return {"1": cls.CAP_1, "2": cls.CAP_2, "3": cls.CAP_3, "4": cls.CAP_4, "5": cls.CAP_5, "6": cls.CAP_6, "7": cls.CAP_7}
