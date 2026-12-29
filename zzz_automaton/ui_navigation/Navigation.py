import math

from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, ClickWhile, GridCell, SendKey
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    ConvertAspectRatio,
    GetGameClientOrigin,
    GetGameClientSize,
    Position,
    Resolution,
    ScreenScale,
)
from automaton_commons.types.PixelColor import PixelColor
from automaton_commons.types.PixelColorArea import PixelColorArea
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.Constants import Vector
from zzz_automaton.screen.Offset import Offset


class _StaticGetter:
    # AHK static `get` property: evaluated on every access
    def __init__(self, getter):
        self._getter = getter

    def __get__(self, instance, owner):
        return self._getter()


class Back:
    NORMAL = PixelDef("0xC01C00", Position.L, AspectRatio.U, "Back.NORMAL", {
        Resolution.FHD: [115, 60, Offset.NONE], Resolution.WUXGA: [115, 120, Offset.NONE],
        Resolution.QHD: [155, 80, Offset.NONE], Resolution.WQXGA: [155, 160, Offset.NONE]
    })
    FEATURES_MENU = PixelDef("0xC01C00", Position.C, AspectRatio.U, "Back.FEATURES_MENU", {
        Resolution.FHD: [1700, 201, Offset.NONE],
        Resolution.QHD: [2284, 268, Offset.NONE]
    })

    # Specific functions only for the most used BACK's
    @classmethod
    def WaitForBackNormalButton(cls, delay=20000):
        return cls.NORMAL.Wait(delay, 0, LoggerModule.LOG_WAIT)

    @staticmethod
    def Once():
        Logger.Log("Pressing back button once", LogLevel.VERYVERBOSE)
        SendKey("esc")


def _ConfirmDefault():
    size = GetGameClientSize()
    return PixelColorArea("0x00CC0D", 0, 0, size[0], size[1], Position.F, AspectRatio.U, Offset.NONE, "Confirm.DEFAULT")


class Confirm:
    DEFAULT = _StaticGetter(_ConfirmDefault)

    # MIDDLE OF THE SCREEN
    # - 1 Option: Confirm
    # - 2 Options: Cancel + Confirm
    # AHK names 1_OPTION, 2_OPTIONS, 3_OPTIONS_2 and 3_OPTIONS_3 are not valid Python identifiers
    # a column: reward screens have their Confirm lower than notices like "Not yet available"
    OPTION_1 = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "Confirm.1_OPTION", {
        Resolution.FHD: [1160, 500, 1179, 900, Offset.NONE],
        Resolution.QHD: [1560, 667, 1585, 1200, Offset.NONE]
    })
    OPTIONS_2 = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "Confirm.2_OPTIONS", {
        Resolution.FHD: [1312, 500, 1332, 900, Offset.NONE],
        Resolution.QHD: [1763, 667, 1790, 1200, Offset.NONE]
    })
    # the red X icon of the Cancel left of OPTIONS_2's Confirm (its green tick icon is what OPTIONS_2 finds)
    OPTIONS_2_CANCEL = PixelDef("0xCB0000", Position.C, AspectRatio.U, "Confirm.2_OPTIONS_CANCEL", {
        Resolution.FHD: [1010, 500, 1029, 900, Offset.NONE],
        Resolution.QHD: [1360, 667, 1385, 1200, Offset.NONE]
    })
    OPTIONS_3_2 = PixelDef("0xB0D700", Position.C, AspectRatio.U, "Confirm.3_OPTIONS_2", {
        Resolution.FHD: [1171, 670, Offset.NONE],
        Resolution.QHD: [1574, 893, Offset.NONE]
    })
    OPTIONS_3_3 = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "Confirm.3_OPTIONS_3", {
        Resolution.FHD: [1475, 670, Offset.NONE],
        Resolution.QHD: [1982, 893, Offset.NONE]
    })

    # BOTTOM OF THE SCREEN
    # - bottom right
    BOTTOM_RIGHT = PixelDef("0x00CC0D", Position.R, AspectRatio.U, "Confirm.BOTTOM_RIGHT", {
        Resolution.FHD: [2205, 1020, Offset.NONE],
        Resolution.QHD: [2963, 1360, Offset.NONE]
    })

    # Specific for Notorious Hunt: TODO

    # "Don't show again" popups: centered band, sized by client height so ultrawide does not widen it
    DONT_SHOW_AGAIN_WIDTH_RATIO = 0.6
    DONT_SHOW_AGAIN_TOP_RATIO = 0.4
    DONT_SHOW_AGAIN_HEIGHT_RATIO = 0.35
    DONT_SHOW_AGAIN_POLL_MS = 150

    # Clicks Confirm on a Cancel + Confirm popup until it is gone: a click before the buttons settle does nothing.
    # Goes on when no such popup shows up within timeout.
    @classmethod
    def AcceptOptions2(cls, timeout):
        ClickWhile(cls.OPTIONS_2, cls.OPTIONS_2, timeout, clickDelay=100, retryMs=500, timeout=timeout + 5000)

    # Clicks Cancel on a Cancel + Confirm popup. False when no such popup shows up within timeout.
    @classmethod
    def CancelOptions2(cls, timeout=50):
        if not cls.OPTIONS_2.Wait(timeout, 0, False):
            return False
        # the buttons slide in: a click before they settle does nothing
        return bool(cls.OPTIONS_2_CANCEL.Click(500, 0, 500))

    # Ticks "Don't show again" and clicks Confirm below it. Returns false if no such popup shows up within timeout.
    @classmethod
    def DontShowAgain(cls, timeout=1200):
        Logger.Log("+=+=+ DontShowAgain +=+=+", LogLevel.DEBUG)
        size = GetGameClientSize()
        origin = GetGameClientOrigin()
        w = int((size[1] * cls.DONT_SHOW_AGAIN_WIDTH_RATIO) + 0.5)
        h = int((size[1] * cls.DONT_SHOW_AGAIN_HEIGHT_RATIO) + 0.5)
        x = origin[0] + ((size[0] - w) // 2)
        y = origin[1] + int((size[1] * cls.DONT_SHOW_AGAIN_TOP_RATIO) + 0.5)

        start = TickCount()
        while True:
            checkbox = LibOCR.LocateLine(x, y, w, h, Locale.GameText("ocr.dont_show_again"), 0.30, [2.0])
            if checkbox or ((TickCount() - start) >= timeout):
                break
            Sleep(cls.DONT_SHOW_AGAIN_POLL_MS)
        if not checkbox:
            return False
        Logger.Log("'Don't show again' popup found, ticking it", LogLevel.INFO)
        Click([checkbox.x + (checkbox.w // 2) - origin[0], checkbox.y + (checkbox.h // 2) - origin[1]], 300)

        belowY = checkbox.y + checkbox.h
        button = LibOCR.LocateLine(x, belowY, w, (y + h) - belowY, Locale.GameText("ocr.confirm"))
        if not button:
            Logger.Log("Ticked 'Don't show again' but couldn't find its Confirm button", LogLevel.WARN)
            return False
        Click([button.x + (button.w // 2) - origin[0], button.y + (button.h // 2) - origin[1]], 500)
        return True


# Searches a specified area for a specific pixel and clicks it if found
def FindAndClick(startPixel, direction, startX=0, startY=0, startDelay=550, depth=200, step=10):
    Logger.Log(" ---> FindAndClick", LogLevel.DEBUG)

    x0 = startX
    y0 = startY
    if startX == 0:
        x0 = startPixel.Get().GetCoords()[0]
    if startY == 0:
        y0 = startPixel.Get().GetCoords()[1]

    iterations = math.ceil(depth / step)
    found = False

    Sleep(startDelay)

    for index in range(iterations):
        offset = step * index
        targetX = x0 + offset if direction == Vector.X else x0
        targetY = y0 + offset if direction == Vector.Y else y0
        Logger.Log(f"Scanning pixel at X: {targetX}, Y: {targetY}with offset:{offset}", LogLevel.VERYVERBOSE)
        scanPixel = PixelColor(startPixel.Get().color, 0, 0, "", "", "", "FindAndClick")
        scanPixel.SetCoords([targetX, targetY])

        if scanPixel.Wait(40, 0, LoggerModule.LOG_WAIT):
            Logger.Log(f"Found pixel at X: {targetX}, Y: {targetY}with offset:{offset}", LogLevel.VERBOSE)
            Click(scanPixel)
            found = True
            break

    Logger.Log("Pixel was found." if found else "Pixel was not found.", LogLevel.VERBOSE)
    Logger.Log(" <--- FindAndClick", LogLevel.DEBUG)
    return found


def GetMoreFeaturesMenu():
    Logger.Log("----> MoreFeaturesMenu Start", LogLevel.DEBUG)

    # ConvertAspectRatio scales a 4K screen up itself, so the grid is laid out in recorded (base) pixels
    scale = ScreenScale()
    x0 = Offset.MORE_FEATURES_X0.GetBase()
    y0 = Offset.MORE_FEATURES_Y0.GetY() / scale
    dx = Offset.MORE_FEATURES_DX.GetBase()
    dy = Offset.MORE_FEATURES_DY.GetBase()
    clickableTiles = []

    # 3 rows x 5 columns grid
    for row in range(1, 4):
        for col in range(1, 6):
            cell = GridCell([x0, y0], col, row, dx, dy)
            tile = ConvertAspectRatio(cell[0], cell[1], Position.C, AspectRatio.U, Offset.NONE)
            clickableTiles.append(tile)
    Logger.Log("<---- MoreFeaturesMenu End", LogLevel.DEBUG)
    return clickableTiles
