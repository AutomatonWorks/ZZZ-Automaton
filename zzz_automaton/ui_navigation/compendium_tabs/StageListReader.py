from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import MouseWheel
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameClientOrigin,
    GetGameClientSize,
    Position,
    Resolution,
)
from automaton_commons.screen.navigation.ScrollShift import ScrollShift
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton import Constants
from zzz_automaton.screen.Offset import Offset


# A long scroll of this list eases out for over a second
class StageListShift(ScrollShift):
    SETTLE_START_POLLS = 16
    SETTLE_MAX_POLLS = 120
    SETTLED_POLLS = 4


# Reads the Compendium stage list with OCR: finds a stage row by name and the Go button of that row
class StageListReader:
    STAGE_LIST_AREA = PixelDef("",      Position.C, AspectRatio.U, "Compendium.STAGE_LIST_AREA", {
        Resolution.FHD: [863,  360, 1459, 863,  Offset.NONE],
        Resolution.QHD: [1150, 480, 1945, 1150, Offset.NONE]
    })
    STAGE_LIST_AREA_NOTO = PixelDef("", Position.C, AspectRatio.U, "Compendium.STAGE_LIST_AREA_NOTO", {
        Resolution.FHD: [863,  540, 1459, 1043, Offset.NONE],
        Resolution.QHD: [1150, 720, 1945, 1390, Offset.NONE]
    })

    # The Go button OCR area, as fractions of the client height (150 px left of the button, 300 px wide at 1440p)
    GO_LEFT_RATIO = 150 / 1440
    GO_WIDTH_RATIO = 300 / 1440

    # OCRs the whole list area in one pass and returns the matched line's absolute
    # {x,y,w,h}, or False if expectedName isn't found anywhere in it.
    @classmethod
    def LocateStageListLine(cls, expectedName, areaBox):
        x, y, w, h = cls._ScreenRect(areaBox)

        if Constants.testingMode:
            pass  # LibOCR.highlight(x, y, w, h, 600)

        Logger.Log("Locating '" + expectedName + "' in the stage list", LogLevel.DEBUG)
        line = LibOCR.RetryLocateLine(x, y, w, h, expectedName, 3)
        if line:
            return line

        # still not visible: the original scroll may have under-registered rather than the
        # text just needing more time, so nudge and recheck up to twice more before giving up
        for _ in range(2):
            Logger.Log("Still no match; nudging scroll once more.", LogLevel.DEBUG)
            cls.ScrollDown(areaBox, 1)
            line = LibOCR.RetryLocateLine(x, y, w, h, expectedName, 2)
            if line:
                return line
        return False

    # Reads the list once before any scroll: the matched line, or False when expectedName isn't on screen.
    @classmethod
    def LocateVisibleLine(cls, expectedName, areaBox):
        x, y, w, h = cls._ScreenRect(areaBox)
        Logger.Log("Looking for '" + expectedName + "' before scrolling", LogLevel.DEBUG)
        line = LibOCR.LocateLine(x, y, w, h, expectedName)
        if line:
            Logger.Log(f"Already on screen at [{line.x}, {line.y}]", LogLevel.VERBOSE)
        return line

    # Returns once the list stands still: a row read while it moves is no longer there when the click lands.
    @staticmethod
    def ScrollDown(areaBox, notches):
        box = areaBox.Get()
        left, top = (int(value) for value in box.GetTopLeftCoords())
        right, bottom = (int(value) for value in box.GetBottomRightCoords())
        x = left + ((right - left) // 16)  # the column of the names and the first material icon
        before = StageListShift.Capture(x, top, bottom)
        MouseWheel("WheelDown", notches)
        StageListShift.WaitSettled(x, top, bottom, before)

    # areaBox in screen coordinates, the space OCR works in
    @staticmethod
    def _ScreenRect(areaBox):
        origin = GetGameClientOrigin()
        box = areaBox.Get()
        topLeft = box.GetTopLeftCoords()
        bottomRight = box.GetBottomRightCoords()
        return (origin[0] + topLeft[0]), (origin[1] + topLeft[1]), (bottomRight[0] - topLeft[0]), (bottomRight[1] - topLeft[1])

    # Searches the Go-button column, one row's height below nameLineY, for the button's own
    # "Go" label, and returns its absolute {x,y,w,h}, or False if not found. buttonX and
    # nameLineY are the coordinate spaces LocateStageListLine and firstGoButton already use.
    @classmethod
    def LocateGoButton(cls, buttonX, nameLineY):
        size = GetGameClientSize()
        origin = GetGameClientOrigin()
        x = origin[0] + buttonX - int((size[1] * cls.GO_LEFT_RATIO) + 0.5)
        y = nameLineY
        w = int((size[1] * cls.GO_WIDTH_RATIO) + 0.5)
        h = Offset.COMP_BTN_Y.Get()

        if Constants.testingMode:
            pass  # LibOCR.highlight(x, y, w, h, 600, "Lime")

        goLine = LibOCR.LocateLine(x, y, w, h, Locale.GameText("ocr.compendium_go"))
        if goLine:
            Logger.Log(f"Go button at y={goLine.y}", LogLevel.VERBOSE)
        return goLine
