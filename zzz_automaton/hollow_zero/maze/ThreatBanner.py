import numpy as np

from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.types.PixelDef import PixelDef
from zzz_automaton.screen.Offset import Offset


class ThreatBanner:
    """The "threat detected" banner, shown for a moment when the enemies appear."""

    # Around its red exclamation
    ALERT = PixelDef("0xE81010", Position.R, AspectRatio.U, "ThreatBanner.ALERT", {
        Resolution.FHD: [2415, 53, 2468, 188, Offset.NONE],
        Resolution.QHD: [3247, 70, 3318, 250, Offset.NONE]
    })
    VARIATION = 30
    # Share of the area that is its red: about 0.11 with the banner, up to 0.001 with the sparks that drift through some arenas
    SHARE = 0.012

    @classmethod
    def IsShown(cls) -> bool:
        area = cls.ALERT.Get()
        try:
            frame = ScreenSnapshot.LiveArea(*area.GetTopLeftCoords(), *area.GetBottomRightCoords())
        except OSError:
            return False
        return cls._IsRed(frame.pixels)

    # `picture` is the whole client area, blue first.
    @classmethod
    def IsIn(cls, picture: np.ndarray) -> bool:
        area = cls.ALERT.Get()
        left, top = area.GetTopLeftCoords()
        right, bottom = area.GetBottomRightCoords()
        return cls._IsRed(picture[top:bottom, left:right])

    @classmethod
    def _IsRed(cls, pixels: np.ndarray) -> bool:
        color = int(cls.ALERT.Get().color, 0)
        red = np.array([color & 0xFF, (color >> 8) & 0xFF, (color >> 16) & 0xFF])
        near = (np.abs(pixels[:, :, :3].astype(int) - red) < cls.VARIATION).all(-1)
        return bool(near.mean() > cls.SHARE)
