from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.hollow_zero.maze.MazePlanner import MazePlanner
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Confirm


class _StaticGetter:
    # AHK static `=>` property: evaluated on every access, so a language change applies at once
    def __init__(self, getter):
        self._getter = getter

    def __get__(self, instance, owner):
        return self._getter()


# =======================================================================================
# Dismisses everything that covers the maze board: dialogues, events and popups.
# Detection is kept to a minimum, it clicks and presses keys until the board is back.
# =======================================================================================

class MazeEvents:
    OPTIONS_AREA = PixelDef("", Position.C, AspectRatio.U, "MazeEvents.OPTIONS_AREA", {
        Resolution.FHD: [583, 630, 1978, 953, Offset.NONE],
        Resolution.QHD: [790, 840, 2650, 1270, Offset.NONE]
    })

    # The red X at the top right of the Gear Coin shop event and its submenus. Pressing 1-4 there buys
    # or opens tiles, so it is left with Esc instead.
    SHOP_CLOSE = PixelDef("0xC01C00", Position.R, AspectRatio.U, "MazeEvents.SHOP_CLOSE", {
        Resolution.FHD: [2417, 57, Offset.NONE],
        Resolution.QHD: [3259, 66, Offset.NONE]
    })
    SHOP_CLOSE_VARIATION = 15
    # The "Enter Store" prompt that shows on the board while the player stands on a shop tile, as option 1
    STORE_PROMPT_AREA = PixelDef("", Position.R, AspectRatio.U, "MazeEvents.STORE_PROMPT_AREA", {
        Resolution.FHD: [1915, 742, 2560, 832, Offset.NONE],
        Resolution.QHD: [2580, 990, 3440, 1110, Offset.NONE]
    })
    STORE_TEXT = _StaticGetter(lambda: Locale.GameText("ocr.maze_store"))
    SHOP_ESC_WAIT_MS = 300

    # Buttons that are always the one to press, the leftmost one when there are several.
    OPTION_TEXTS = _StaticGetter(lambda: [Locale.GameText("ocr.maze_remove"), Locale.GameText("ocr.maze_recover"),
                                          Locale.GameText("ocr.maze_confirm"), Locale.GameText("ocr.maze_discard")])
    OPTION_THRESHOLD = 0.25
    # the white italic button labels (the card picks' "Recover HP") read as nothing at 1080 high without it
    OPTION_OCR_SCALE = 2
    OPTION_KEY = "1"
    OPTION_KEYS = ["1", "2", "3", "4"]
    # OCR is slow, the buttons are only looked for by text this often, the keys go out on every call
    OCR_INTERVAL_MS = 1000
    # Space is pressed twice per call: the first press completes the text being typed, the second one goes to the next line
    SPACE_PRESSES = 2
    SPACE_GAP_MS = 30
    KEY_HOLD_MS = 15
    LOG_INTERVAL_MS = 2000
    lastOcr = 0
    lastKeysLog = 0

    @classmethod
    def Dismiss(cls):
        if cls.SHOP_CLOSE.Wait(25, cls.SHOP_CLOSE_VARIATION, False):
            Logger.Log("Event: shop screen, pressing Esc", LogLevel.DEBUG)
            SendKey("Esc")
            Sleep(cls.SHOP_ESC_WAIT_MS)
            return
        if Confirm.DEFAULT.Click(25, 0, 25):
            Logger.Log("Event: clicked a green check", LogLevel.DEBUG)
            return
        if (TickCount() - cls.lastOcr) >= cls.OCR_INTERVAL_MS:
            cls.lastOcr = TickCount()
            if LibOCR.ClickWord(LibOCR.FromArea(cls.OPTIONS_AREA, cls.OPTION_OCR_SCALE), cls.OPTION_TEXTS, cls.OPTION_THRESHOLD):
                return
        if (TickCount() - cls.lastKeysLog) >= cls.LOG_INTERVAL_MS:
            cls.lastKeysLog = TickCount()
            Logger.Log("Event: pressing Space and " + MazePlanner.JoinKeys(cls.OPTION_KEYS), LogLevel.VERBOSE)
        for _ in range(cls.SPACE_PRESSES):
            SendKey("Space", cls.KEY_HOLD_MS)
            Sleep(cls.SPACE_GAP_MS)
        for key in cls.OPTION_KEYS:
            Send("{" + key + " down}")
        Sleep(cls.KEY_HOLD_MS)
        for key in cls.OPTION_KEYS:
            Send("{" + key + " up}")

    # Option 1 must never be pressed there, it walks into the shop.
    @classmethod
    def IsStorePrompt(cls):
        result = LibOCR.FromArea(cls.STORE_PROMPT_AREA)
        if not result:
            return False
        for word in result.words:
            if LibOCR.NameMatches(word.text, cls.STORE_TEXT, cls.OPTION_THRESHOLD):
                return True
        return False
