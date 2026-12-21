import numpy as np

from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.screen.Offset import Offset


# Up/Down select the entry above or below the highlighted (blue) one in the compendium's left column.
# The column is read along a probe line near its right edge, where entry titles do not reach.
class CompendiumList:

    PROBE_TOP = PixelDef("", Position.C, AspectRatio.U, "CompendiumList.PROBE_TOP", {
        Resolution.FHD: [749, 323, Offset.NONE],
        Resolution.QHD: [1012, 430, Offset.NONE],
    })
    PROBE_BOTTOM = PixelDef("", Position.C, AspectRatio.U, "CompendiumList.PROBE_BOTTOM", {
        Resolution.FHD: [749, 942, Offset.NONE],
        Resolution.QHD: [1012, 1256, Offset.NONE],
    })
    COLUMN_CENTER = PixelDef("", Position.C, AspectRatio.U, "CompendiumList.COLUMN_CENTER", {
        Resolution.FHD: [621, 323, Offset.NONE],
        Resolution.QHD: [841, 430, Offset.NONE],
    })
    UP_HINT = PixelDef("", Position.C, AspectRatio.U, "CompendiumList.UP_HINT", {
        Resolution.FHD: [433, 380, Offset.NONE],
        Resolution.QHD: [590, 507, Offset.NONE],
    })
    DOWN_HINT = PixelDef("", Position.C, AspectRatio.U, "CompendiumList.DOWN_HINT", {
        Resolution.FHD: [433, 893, Offset.NONE],
        Resolution.QHD: [590, 1190, Offset.NONE],
    })

    # QHD pixels: the probe line is 826 px tall there.
    PROBE_HEIGHT_QHD = 826
    MIN_BOX_HEIGHT_QHD = 40
    # Text and the timer bar (yellow, or orange when it runs out soon) of a Combat entry split the box's blue;
    # gaps this small stay one box.
    MAX_BOX_GAP_QHD = 40
    # How far past the box's edge the click lands: inside the neighbour entry.
    STEP_PAST_EDGE_QHD = 40

    def __init__(self, name: str, marker, upKey: str, downKey: str, style) -> None:
        self.name = name
        self.marker = marker
        self.upKey = upKey
        self.downKey = downKey
        self._hints = [{"rows": [[{"key": upKey, "label": upKey.upper()}]], "at": self.UP_HINT, "style": style},
                       {"rows": [[{"key": downKey, "label": downKey.upper()}]], "at": self.DOWN_HINT,
                        "style": style}]

    def IsOnScreen(self):
        return self.marker.IsOnScreen()

    def Hints(self) -> list:
        return self._hints

    def Keys(self) -> dict:
        return {self.upKey: lambda: self.Step(-1), self.downKey: lambda: self.Step(1)}

    def Step(self, direction: int) -> None:
        top = self.PROBE_TOP.GetCoords()
        bottom = self.PROBE_BOTTOM.GetCoords()
        scale = (bottom[1] - top[1]) / self.PROBE_HEIGHT_QHD
        pixels = ScreenSnapshot.AreaPixels(top[0], top[1], 1, (bottom[1] - top[1]) + 1)[:, 0, :3].astype(int)
        box = self.FindBox(pixels, scale)
        Logger.Log(f"{self.name}: step {direction}, box {box} below y {top[1]}", LogLevel.DEBUG)
        if box is None:
            return
        past = round(self.STEP_PAST_EDGE_QHD * scale)
        targetY = (top[1] + box[0] - past) if (direction < 0) else (top[1] + box[1] + past)
        columnX = self.COLUMN_CENTER.GetCoords()[0]
        if (targetY < top[1]) or (targetY > bottom[1]):
            # The neighbour is out of view: scroll it in; the next press selects it.
            wheel = "WheelUp" if (direction < 0) else "WheelDown"
            Logger.Log(f"{self.name}: {wheel}, target y {targetY} outside the list", LogLevel.DEBUG)
            MouseClick(wheel, columnX, (top[1] + bottom[1]) // 2, 1, 0)
        else:
            Logger.Log(f"{self.name}: click {columnX},{targetY}", LogLevel.DEBUG)
            MouseClick("left", columnX, targetY, 1, 0)

    # (first, last) row of the highlighted box along the probe line, or None. pixels: rows of B, G, R.
    @classmethod
    def FindBox(cls, pixels: np.ndarray, scale: float):
        blueChannel, green, red = pixels[:, 0], pixels[:, 1], pixels[:, 2]
        blue = (blueChannel > 180) & (red < 120) & (green < 160)
        timerBar = (red > 200) & (green > 60) & (blueChannel < 80)
        first = cls._FirstRun(blue, round(cls.MIN_BOX_HEIGHT_QHD * scale))
        if first is None:
            return None
        coloured = np.nonzero(blue | timerBar)[0]
        last = first
        for row in coloured[coloured > first]:
            if (row - last) > round(cls.MAX_BOX_GAP_QHD * scale):
                break
            last = int(row)
        return first, last

    @staticmethod
    def _FirstRun(mask: np.ndarray, minLength: int):
        start = None
        for row, on in enumerate(mask):
            if on and (start is None):
                start = row
            elif (not on) and (start is not None):
                if (row - start) >= minLength:
                    return start
                start = None
        if (start is not None) and ((len(mask) - start) >= minLength):
            return start
        return None
