from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.i18n.Locale import Locale
from automaton_commons.screen.LibScreen import IsUltrawide
from automaton_commons.utils.AccountSettings import AccountSettings
from automaton_commons.utils.Logger import Logger, LogLevel
from zzz_automaton.Constants import BatteryDefaults, Coffee, Ini
from zzz_automaton.types.DailiesArea import DailiesArea

# Game-domain ini validators (coffee, dailies area, team preset, battery).


def _Integer(value, fallback):
    # AHK Integer(Trim(value)): objects and non-numeric text fall back, decimals truncate, 0x.. is hex
    if not isinstance(value, (str, int, float)):
        return fallback
    text = str(value).strip()
    try:
        if text.lower().startswith(("0x", "-0x")):
            return int(text, 16)
        return int(float(text))
    except (ValueError, OverflowError):
        return fallback


class GameIni:
    @staticmethod
    def ValidateSavedBattery(value):
        Logger.Log(f"===> ValidateSavedBattery: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, BatteryDefaults.AMOUNT)

        if num < 1 or num > 9999:
            Logger.Log(f"Invalid Battery: {value} (out of range)", LogLevel.WARN)
            return BatteryDefaults.AMOUNT
        return num

    @staticmethod
    def ValidateSavedNotoriousRuns(value):
        Logger.Log(f"===> ValidateSavedNotoriousRuns: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, 9)

        if num < 1 or num > 9:
            Logger.Log(f"Invalid NotoHuntRuns: {value} (out of range)", LogLevel.WARN)
            return 9
        return num

    # =======================
    # Validate the .conf file
    # =======================
    @staticmethod
    def ValidateCoffee(value):
        Logger.Log(f"===> ValidateCoffee: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, 0)
        return Coffee.ESPRESSO if num == Coffee.ESPRESSO else Coffee.SPECIAL

    @staticmethod
    def ValidateDailiesArea(value):
        Logger.Log(f"===> ValidateDailiesArea: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, DailiesArea.WAIFEI)
        return num if (num >= DailiesArea.SIXTH_STREET and num <= DailiesArea.Max()) else DailiesArea.WAIFEI

    @staticmethod
    def IsDailiesAreaWaifei():
        return GameIni.ValidateDailiesArea(AccountSettings.Read("DailiesArea", DailiesArea.WAIFEI)) == DailiesArea.WAIFEI

    # Unset or non-numeric means the first tile; a number outside the visible grid fails loud
    # instead of silently picking another promoter.
    @staticmethod
    def ValidatePromoter(value, maxValue, outOfRangeId):
        Logger.Log(f"===> ValidatePromoter: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, 1)
        if (num < 1) or (num > maxValue):
            message = Locale.Get(outOfRangeId).replace("{value}", str(num)).replace("{max}", str(maxValue))
            raise ValueError(message)
        return num

    @staticmethod
    def ValidateTrainingTarget(value, maxValue=None):
        Logger.Log(f"===> ValidateTrainingTarget: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, 0)
        return num if (num >= 0 and (maxValue is None or num <= maxValue)) else 0

    @staticmethod
    def ValidateTeamPreset(value):
        Logger.Log(f"===> ValidateTeamPreset: {value}", LogLevel.VERYVERBOSE)
        num = _Integer(value, 0)

        errorMsg = f"\nPlease open {Ini.Config.NAME} and change the value of the keys under 'TeamPresetPosition'"
        if num < 1:
            GuiBridge.Alert("No team preset was configured!" + errorMsg, "Team Preset")
            return None

        maxPreset = 21 if IsUltrawide() else 20
        if num > maxPreset:
            GuiBridge.Alert(f"Team preset can't be over {maxPreset}." + errorMsg, "Team Preset")
            return None

        return num
