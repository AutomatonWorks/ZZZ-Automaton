import re

from automaton_commons.screen.capture.LibOCR import SCAN_TRANSFORMS, LibOCR
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.screen.GameLabel import GameLabel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.utils.battery import BatteryRefill


class BatteryCheck:
    # a refill short of a run asks again; more rounds than this means the restore is not taking
    MAX_RESTORES = 5

    # The HUD digits read at their own size, in under half the time of scale 3; the usual sweep is the fallback.
    # Reading the band without text detection was faster but merged the gap before the slash: 136/240 -> 1361/240.
    # The passes in between are the ones that keep a stock of a single digit.
    BATTERY_TRANSFORMS = ({"scale": 1}, {"scale": 1.5}, {"scale": 2, "invertcolors": True}) + SCAN_TRANSFORMS

    # "<current> / <max>"; the slash is sometimes read as a 1 (073/240 -> 0731240)
    FRACTION = r"(?<!\d)(\d{3}(?=\s*1240(?!\d))|\d+(?=\s*/))\s*[/1]\s*\d+"

    # OCR band covering the top-right battery readout "<current> / <max>". Color is unused
    # (OCR, not PixelSearch). X spans screen-center to the right edge so the readout is always inside.
    BATTERY_AREA = PixelDef("",  Position.C, AspectRatio.W, "BatteryCheck.BATTERY_AREA", {
        Resolution.FHD:   [ 960, 50, 1920, 100, Offset.NONE], Resolution.WUXGA: [960, 110, 1920, 155, Offset.NONE],
        Resolution.QHD:   [1280, 65, 2560, 130, Offset.NONE], Resolution.WQXGA: [1280, 160, 2560, 204, Offset.NONE]
    })
    RESTORE_BATTERY = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "BatteryCheck.RESTORE_BATTERY", {
        Resolution.FHD: [1322, 766, Offset.NONE],
        Resolution.QHD: [1776, 1021, Offset.NONE]
    })
    LIGHTNING = PixelDef("0xFFB900", Position.C, AspectRatio.U, "BatteryCheck.LIGHTNING", {
        Resolution.FHD: [1132, 532, Offset.NONE],
        Resolution.QHD: [1521, 709, Offset.NONE]
    })
    BOTTOM_RIM = PixelDef("0xE900FF", Position.C, AspectRatio.U, "BatteryCheck.BOTTOM_RIM", {
        Resolution.FHD: [1132, 560, Offset.NONE],
        Resolution.QHD: [1521, 747, Offset.NONE]
    })
    LETTERS = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "BatteryCheck.LETTERS", {
        Resolution.FHD: [1132, 618, Offset.NONE],
        Resolution.QHD: [1521, 824, Offset.NONE]
    })
    LETTERS_DE = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "BatteryCheck.LETTERS_DE", {
        Resolution.FHD: [1081, 609, 1197, 642, Offset.NONE],
        Resolution.QHD: [1455, 812, 1610, 856, Offset.NONE]
    })

    @staticmethod
    def _BatteryFilter(bat):
        # strip non-numeric
        bat = re.sub(r"\D", "", bat)
        # strip leading zeros, but keep a single 0 when the number is all zeros
        bat = re.sub(r"^0+", "", bat)
        return "0" if (bat == "") else bat

    @classmethod
    def ReadBattery(cls, default="80"):
        return cls.ReadBatteryBar(default)[0]

    @classmethod
    def ReadBatteryBar(cls, default="80"):
        """(battery, backup charge, ether batteries) from the bar "<current> / <max> | <BBC> | <EB>":
        battery is `default` when unread, the two stocks None when unread."""
        Logger.Log("+=+=+ ReadBattery +=+=+", LogLevel.VERBOSE)
        area = cls.BATTERY_AREA.Get()
        if not area:
            Logger.Log(">>> Battery: game window unavailable. Defaulting to 80", LogLevel.ERROR)
            return default, None, None

        c1 = area.GetTopLeftCoords()
        c2 = area.GetBottomRightCoords()
        x = c1[0]
        y = c1[1]
        w = c2[0] - c1[0]
        h = c2[1] - c1[1]
        Logger.Log(f">>> Battery OCR band: [{x},{y}] {w}x{h}", LogLevel.VERBOSE)
        # LibOCR.highlight(x, y, w, h, 250, "Red", 1)

        # The "<current> / <max>" fraction is the only slash-delimited pair in the band, followed by the
        # backup charge and ether battery counts. A pass that drops a count is not taken while another
        # pass may read all three; the first one with the fraction is still the fallback.
        result = LibOCR.Scan(x, y, w, h, cls.FRACTION + r"\D+\d+\D+\d+", cls.BATTERY_TRANSFORMS)
        if result:
            Logger.Log(f">>> Battery OCR raw: '{result.text}'", LogLevel.VERBOSE)
            m = re.search(cls.FRACTION, result.text)
            if m:
                battery = cls._BatteryFilter(m.group(1))
                Logger.Log(">>> Battery parsed: " + battery, LogLevel.DEBUG)
                # the backup charge and ether battery counts follow the fraction
                stock = re.findall(r"\d+", result.text[m.end():])
                if len(stock) >= 2:
                    Logger.Log(f">>> Stock parsed: BBC {stock[0]}, EB {stock[1]}", LogLevel.DEBUG)
                    return battery, int(stock[0]), int(stock[1])
                return battery, None, None
            # No slash recovered: the leftmost number in the band is the current battery.
            m = re.search(r"\d+", result.text)
            if m:
                battery = cls._BatteryFilter(m.group(0))
                Logger.Log(">>> Battery parsed (no slash, leftmost): " + battery, LogLevel.DEBUG)
                return battery, None, None
        Logger.Log(">>> OCR Read Battery error!!! Defaulting to 80", LogLevel.ERROR)
        return default, None, None

    @classmethod
    def IsRestoreDialogShown(cls):
        if not cls.RESTORE_BATTERY.Wait(500):
            return False
        bbcSlotShown = (cls.LIGHTNING.Wait(500)
                        and cls.BOTTOM_RIM.Wait(500)
                        and GameLabel(cls.LETTERS, cls.LETTERS_DE).Wait(500))
        return bool(bbcSlotShown or BatteryRefill.IsBbcSlotMissing(500))

    @classmethod
    def CheckRestoreBatteryScreen(cls):
        """0 with no restore dialog, 1 after restoring from the run's refill budget, 2 when it was cancelled."""
        Logger.Log("----> CheckRestoreBatteryScreen Start", LogLevel.DEBUG)
        if not cls.IsRestoreDialogShown():
            Logger.Log("<---- CheckRestoreBatteryScreen End with value 0", LogLevel.DEBUG)
            return 0
        Logger.Log("------------------ Not enough Battery! ------------------", LogLevel.WARN)
        result = BatteryRefill.Restore()
        Logger.Log(f"<---- CheckRestoreBatteryScreen End with value {result}", LogLevel.DEBUG)
        return result

    @classmethod
    def ResolveRestore(cls, retry):
        """Restores until the run has its battery: `retry` clicks the button that asked again (Next,
        Continue). 0 when no dialog showed, 1 when restored, 2 when cancelled."""
        result = cls.CheckRestoreBatteryScreen()
        restored = 0
        while result == BatteryRefill.RESTORED:
            restored += 1
            retry()
            if restored < cls.MAX_RESTORES:
                result = cls.CheckRestoreBatteryScreen()
            elif cls.IsRestoreDialogShown():
                return BatteryRefill.Cancel(f"the run still lacks battery after {restored} restores")
            else:
                result = 0
        if result == 0:
            return BatteryRefill.RESTORED if restored else 0
        return result
