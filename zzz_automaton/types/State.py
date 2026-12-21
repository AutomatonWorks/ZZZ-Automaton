from automaton_commons.types.StateCore import StateCore
from automaton_commons.utils.config.IniFile import IniRead
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.Constants import Ini
from zzz_automaton.utils.battery.RefillPlan import RefillBudget
from zzz_automaton.utils.config.GameIni import GameIni


class State(StateCore):
    def __init__(self):
        super().__init__()
        self.batteryValid = False
        self.espresso = False
        self.notoriousRuns = 0
        self.notoriousRunsValid = False
        # the battery OCR read before the picker, None when the read failed
        self.detectedBattery = None
        # backup charge and ether batteries from the same bar, None when unread
        self.ownedStock = (None, None)
        # what the run may restore; empty unless the picker's refill modal planned one
        self.refillBudget = RefillBudget()

    # =========
    # Setters
    # =========

    def SetDetectedBattery(self, battery):
        """battery: int read from the HUD, or None when the OCR failed"""
        self.detectedBattery = battery
        Logger.Log(f">> STATE - Detected battery set to: {battery}", LogLevel.DEBUG)

    def SetOwnedStock(self, bbc, eb):
        self.ownedStock = (bbc, eb)
        Logger.Log(f">> STATE - Owned stock set to: BBC {bbc}, EB {eb}", LogLevel.DEBUG)

    def SetRefillBudget(self, budget: RefillBudget):
        self.refillBudget = budget
        Logger.Log(f">> STATE - Refill budget set to: {budget}", LogLevel.DEBUG)

    def SetBattery(self, batt):
        """batt: int, battery amount"""
        self.SetEnergy(batt)

    def SetBatteryRuns(self, runs):
        """runs: list, computed per-run battery breakdown"""
        self.SetRuns(runs)

    def SetBatteryValid(self, flag):
        """flag: bool, whether the battery value has been validated"""
        self.batteryValid = flag
        Logger.Log(">> STATE - BatteryValid set to: " + ("True" if flag else "False"), LogLevel.DEBUG)

    def SetEspresso(self, flag):
        """flag: bool, True to use 60-energy espresso, false for 80-energy special"""
        self.espresso = flag
        Logger.Log(">> STATE - Espresso set to: " + ("True" if flag else "False"), LogLevel.DEBUG)

    def SetNotoriousRuns(self, count):
        """count: int, number of Notorious Hunt runs"""
        self.notoriousRuns = count
        Logger.Log(f">> STATE - Runs set to: {self.notoriousRuns}", LogLevel.DEBUG)

    def SetNotoriousRunsValid(self, flag):
        """flag: bool, whether the notorious runs value has been validated"""
        self.notoriousRunsValid = flag
        Logger.Log(">> STATE - RunsValid set to: " + ("True" if flag else "False"), LogLevel.DEBUG)

    # =========
    # Getters
    # =========

    def GetBattery(self):
        return self.GetEnergy()

    def GetBatteryRuns(self):
        return self.GetRuns()

    def IsBatteryValid(self):
        return self.batteryValid

    def IsEspresso(self):
        """True if using 60-energy espresso"""
        return self.espresso

    def GetNotoriousRuns(self):
        return self.notoriousRuns

    def GetDetectedBattery(self):
        return self.detectedBattery

    def GetOwnedStock(self):
        """(backup charge, ether batteries), each None when unread"""
        return self.ownedStock

    def GetRefillBudget(self) -> RefillBudget:
        return self.refillBudget

    def IsNotoriousRunsValid(self):
        return self.notoriousRunsValid

    # =========
    # Clearers
    # =========

    def ClearNotoriousRuns(self):
        self.notoriousRuns = 0
        Logger.Log(">> STATE - Notorious runs cleared", LogLevel.DEBUG)

    def SaveExtra(self, fields):
        from zzz_automaton.types.StageTypeDatabase import StageType  # needs the StageDatabase port

        if self.stageTypeID == StageType.NOTORIOUS_HUNT:
            fields["NotoriousRuns"] = self.notoriousRuns

    def LoadExtra(self, savIniFile):
        iniNotoRuns = min(3, int(IniRead(savIniFile, Ini.Save.Section.STATE, "NotoriousRuns", 3)))
        Logger.Log(f"iniNotoRuns: {iniNotoRuns} - Type(iniNotoRuns): {type(iniNotoRuns).__name__}", LogLevel.VERBOSE)
        notoRuns = GameIni.ValidateSavedNotoriousRuns(iniNotoRuns)
        Logger.Log(f"ValidateSaved notoRuns: {notoRuns} - Type(notoRuns): {type(notoRuns).__name__}", LogLevel.VERYVERBOSE)
        self.SetNotoriousRuns(notoRuns)

    # ToString
    def ToString(self):
        from zzz_automaton.types.StageDatabase import StageDatabase  # needs the StageDatabase port
        from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase  # needs the StageDatabase port

        stageTypeDB = StageTypeDatabase.GetInstance()
        stageDB = StageDatabase.GetInstance()

        runString = ""
        if self.stageTypeID == StageType.NOTORIOUS_HUNT:
            runString += (
                "N.Hunt Runs:\t" + str(self.notoriousRuns) + "\n"
                + "Valid:\t\t" + ("True" if self.notoriousRunsValid else "False") + "\n"
            )
        else:
            runString += (
                "Battery:\t" + str(self.GetEnergy()) + "\n"
                + "Battery Runs:\t" + Logger.ArrayToString(self.GetRuns()) + "\n"
                + "Valid:\t\t" + ("True" if self.batteryValid else "False") + "\n"
            )
        if self.IsInteractiveAuto():
            runString += "Espresso:\t" + ("True" if self.espresso else "False") + "\n"

        sType = stageTypeDB.GetById(self.stageTypeID)
        stageName = stageDB.GetNameByID(self.stageTypeID, self.stageID)
        return (
            "\n======================================================\n"
            + "The following was selected:\n"
            + "Type:\t\t" + str(sType.name) + " - ID(" + str(sType.id) + ")\n"
            + "Stage:\t\t" + str(stageName) + " - ID(" + str(self.stageID) + ")\n"
            + runString
            + "Full Auto:\t" + ("True" if self.interactiveAuto else "False") + "\n"
            + "======================================================"
        )
