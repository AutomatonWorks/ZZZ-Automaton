"""GreyText: whether the popup on screen has a grey body text under its title. A notice without a title is all white."""

import numpy as np

from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.types.PixelDef import PixelDef
from yorha import Sleep, TickCount
from zzz_automaton.screen.Offset import Offset


class GreyText:
    GREY = 0xB2
    WHITE = 0xFF
    # the edges of white letters have some of that grey too, far below this share
    GREY_SHARE = 0.25
    POLL_MS = 50

    # the middle of the popup's text, above its buttons
    AREA = PixelDef("", Position.C, AspectRatio.U, "GreyText.AREA", {
        Resolution.FHD: [632, 432, 1928, 621, Offset.NONE],
        Resolution.QHD: [856, 576, 2584, 828, Offset.NONE]
    })
    name = "GreyText"

    @classmethod
    def IsShown(cls) -> bool:
        area = cls.AREA.Get()
        if not area:
            return False
        pixels = ScreenSnapshot.LiveArea(*area.GetTopLeftCoords(), *area.GetBottomRightCoords()).pixels[:, :, :3]
        grey = np.count_nonzero(np.all(pixels == cls.GREY, axis=2))
        white = np.count_nonzero(np.all(pixels == cls.WHITE, axis=2))
        return (grey > 0) and ((grey / (grey + white)) >= cls.GREY_SHARE)

    @classmethod
    def Wait(cls, timeout=50, variation=0, log=True) -> bool:
        start = TickCount()
        while not cls.IsShown():
            if (TickCount() - start) >= timeout:
                return False
            Sleep(cls.POLL_MS)
        return True
