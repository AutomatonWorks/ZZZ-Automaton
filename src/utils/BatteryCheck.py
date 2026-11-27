import re

from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.LibOCR import SCAN_TRANSFORMS, LibOCR
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.AccountSettings import AccountSettings
from automaton_commons.utils.IniValidator import IniValidator
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.Constants import Ini
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.utils.Report import GlobalReport


class BatteryCheck:
    # The HUD digits read at their own size, in under half the time of scale 3; the usual sweep is the fallback.
    # Reading the band without text detection was faster but merged the gap before the slash: 136/240 -> 1361/240.
    BATTERY_TRANSFORMS = ({"scale": 1},) + SCAN_TRANSFORMS

    # OCR band covering the top-right battery readout "<current> / <max>". Color is unused
    # (OCR, not PixelSearch). X spans screen-center to the right edge so the readout is always inside.
    BATTERY_AREA = PixelDef("",  Position.C, AspectRatio.W, "BatteryCheck.BATTERY_AREA", {
        Resolution.FHD:   [ 960, 50, 1920, 100, Offset.NONE], Resolution.WUXGA: [960, 110, 1920, 155, Offset.NONE],
        Resolution.QHD:   [1280, 65, 2560, 130, Offset.NONE]
    })
    RESTORE_BATTERY = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "BatteryCheck.RESTORE_BATTERY", {
        Resolution.FHD: [1322, 766, Offset.NONE],
        Resolution.QHD: [1776, 1021, Offset.NONE]
    })
    CONFIRM_USAGE = PixelDef("",         Position.C, AspectRatio.U, "BatteryCheck.CONFIRM_USAGE", {
        Resolution.FHD: [1276, 750, Offset.NONE],
        Resolution.QHD: [1715, 1000, Offset.NONE]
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

    @staticmethod
    def _BatteryFilter(bat):
        # strip non-numeric
        bat = re.sub(r"\D", "", bat)
        # strip leading zeros, but keep a single 0 when the number is all zeros
        bat = re.sub(r"^0+", "", bat)
        return "0" if (bat == "") else bat

    @classmethod
    def ReadBattery(cls, default="80"):
        Logger.Log("+=+=+ ReadBattery +=+=+", LogLevel.DEBUG)
        area = cls.BATTERY_AREA.Get()
        if not area:
            Logger.Log(">>> Battery: game window unavailable. Defaulting to 80", LogLevel.ERROR)
            return default

        c1 = area.GetTopLeftCoords()
        c2 = area.GetBottomRightCoords()
        x = c1[0]
        y = c1[1]
        w = c2[0] - c1[0]
        h = c2[1] - c1[1]
        Logger.Log(f">>> Battery OCR band: [{x},{y}] {w}x{h}", LogLevel.DEBUG)
        # LibOCR.highlight(x, y, w, h, 250, "Red", 1)

        # The "<current> / <max>" fraction is the only slash-delimited pair in the band,
        # so we OCR the whole strip and pull the number sitting left of the slash.
        result = LibOCR.Scan(x, y, w, h, r"\d+\s*/\s*\d+", cls.BATTERY_TRANSFORMS)
        if result:
            Logger.Log(f">>> Battery OCR raw: '{result.text}'", LogLevel.DEBUG)
            m = re.search(r"(\d+)\s*/\s*\d+", result.text)
            if m:
                battery = cls._BatteryFilter(m.group(1))
                Logger.Log(">>> Battery parsed: " + battery, LogLevel.DEBUG)
                return battery
            # No slash recovered: the leftmost number in the band is the current battery.
            m = re.search(r"\d+", result.text)
            if m:
                battery = cls._BatteryFilter(m.group(0))
                Logger.Log(">>> Battery parsed (no slash, leftmost): " + battery, LogLevel.DEBUG)
                return battery
        Logger.Log(">>> OCR Read Battery error!!! Defaulting to 80", LogLevel.ERROR)
        return default

    @classmethod
    def CheckRestoreBatteryScreen(cls):
        Logger.Log("----> CheckRestoreBatteryScreen Start", LogLevel.DEBUG)

        battBackup = IniValidator.ValidateBool(AccountSettings.Read("use_battery_backup", True))

        # Let's check if we are trying to restore Battery and that battery backup is in that position to avoid using Ether Batteries or Polychromes
        if (cls.RESTORE_BATTERY.Wait(500)
                and cls.LIGHTNING.Wait(500)
                and cls.BOTTOM_RIM.Wait(500)
                and cls.LETTERS.Wait(500)):
            if battBackup:
                Logger.Log("------------------ Not enough Battery! ------------------", LogLevel.WARN)
                Logger.Log(f"You set 'use_battery_backup' to 1 in '{Ini.Config.NAME}'", LogLevel.WARN)
                Logger.Log("and you'll use some Battery Backup to do this run", LogLevel.WARN)
                Logger.Log("", LogLevel.WARN)  # empty line
                Logger.Log("Set 'use_battery_backup' to 0 to disable this behavior.", LogLevel.WARN)
                Logger.Log("---------------------------------------------------------", LogLevel.WARN)

                GlobalReport.CombatBatteryRestored()
                Click(cls.RESTORE_BATTERY)
                Click(cls.CONFIRM_USAGE, 500)
                Click(cls.CONFIRM_USAGE, 1000)

                Logger.Log("<---- CheckRestoreBatteryScreen End with value 1", LogLevel.DEBUG)
                return 1
            else:
                Logger.Log("------------------ Not enough Battery! ------------------", LogLevel.WARN)
                Logger.Log(f"You set 'use_battery_backup' to 0 in '{Ini.Config.NAME}'", LogLevel.WARN)
                Logger.Log("so you wont use your Battery Backup to do this run", LogLevel.WARN)
                Logger.Log("", LogLevel.WARN)  # empty line
                Logger.Log("Set 'use_battery_backup' to 1 to enable using it.", LogLevel.WARN)
                Logger.Log("---------------------------------------------------------", LogLevel.WARN)

                Sleep(500)
                SendKey("Esc")
                Sleep(1000)

                Logger.Log("<---- CheckRestoreBatteryScreen End with value 2", LogLevel.DEBUG)
                return 2
        # No restore screen detected
        Logger.Log("<---- CheckRestoreBatteryScreen End with value 0", LogLevel.DEBUG)
        return 0
