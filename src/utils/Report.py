from automaton_commons.utils.ImageLoader import ImageLoader
from automaton_commons.utils.ReportCore import ReportCore
from zzz_automaton.Constants import Coffee
from zzz_automaton.types.State import State
from zzz_automaton.utils.Lock import Lock


class Report(ReportCore):
    def __init__(self):
        super().__init__()
        # Set by EndReport so a caller that wraps a macro knows the macro already showed its report
        self.ended = False
        self.combatEntry = None
        self.combatRuns = 0
        self.combatBattery = 0
        self.combatBatteryPerRun = 0
        self.batteryWasRestored = False
        self.combatDeathRun = 0
        self.combatOpen = False

    def EndReport(self):
        super().EndReport()
        self.ended = True

    DAILIES = "Dailies"
    BATTLEPASS = "BattlePass"
    EMAIL = "E-Mail"
    TEMPLE = "Temple"
    RIDU = "Ridu Weekly"
    NOTOHUNT = "Notorious Hunt rewards"
    HOLLOW_ZERO = "Hollow Zero"
    OUTPOSTS = "Outposts"
    COMBAT = "Combat"
    MACRO = "Macro"
    REMOTE_MACRO = "Remote macro"

    ALREADY_CLAIMED = "already claimed"
    NOTHING_TO_CLAIM = "nothing to claim"
    HOLLOW_ZERO_CAPPED = "weekly rewards claimed"
    OUTPOSTS_CAPPED = "weekly cap reached"
    OUTPOSTS_LOCKED = "weekly cap already reached"
    OUTPOSTS_GAVE_UP = "stopped after 4 tries: the team died"

    DAILIES_ENERGY = "Do dailies and battery"
    DAILIES_ENERGY_PRESET = "Do dailies and battery (saved stage)"
    DAILIES_ONLY = "Do dailies"

    @staticmethod
    def Runs(amount):
        return f"{amount} " + ("run" if amount == 1 else "runs")

    @staticmethod
    def Commissions(amount):
        return f"{amount} " + ("commission" if amount == 1 else "commissions")

    # COMBAT

    # Plain text of the combat selection, for the log and the no-host fallback
    @classmethod
    def SelectedCombat(cls, ignoreAmount=0):
        from zzz_automaton.types.StageDatabase import StageDatabase  # needs the StageDatabase port
        from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase  # needs the StageDatabase port

        gameState = State.GetInstance()
        stageTypeDB = StageTypeDatabase.GetInstance()
        stageDB = StageDatabase.GetInstance()

        stageTypeID = gameState.GetStageTypeID()
        stageID = gameState.GetStageID()

        msg = "Selected combat for the following:\n"
        msg += cls.listPrefix + "Stage Type: " + str(stageTypeDB.GetNameByID(stageTypeID)) + "\n"
        msg += cls.listPrefix + "Stage: " + str(stageDB.GetNameByID(stageTypeID, stageID)) + "\n"

        if stageTypeID != StageType.NOTORIOUS_HUNT:

            if ignoreAmount:
                if Lock.IsUnlocked(Lock.DAILIES):
                    msg += cls.listPrefix + "Coffee: "
                    msg += ("+" + str(Coffee.ESPRESSO)) if gameState.IsEspresso() else ("+" + str(Coffee.SPECIAL))
            else:
                msg += cls.listPrefix + "Battery: " + str(gameState.GetBattery())
                if Lock.IsUnlocked(Lock.DAILIES):
                    msg += ("+" + str(Coffee.ESPRESSO)) if gameState.IsEspresso() else ("+" + str(Coffee.SPECIAL))
        else:
            msg += "???" if ignoreAmount else (cls.listPrefix + "Runs: " + str(gameState.GetNotoriousRuns()))
        return msg

    # Header of the report window: the stage artwork and the battery / coffee / runs rows
    @classmethod
    def CombatHeader(cls, ignoreAmount=0):
        from zzz_automaton.types.StageDatabase import StageDatabase  # needs the StageDatabase port
        from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase  # needs the StageDatabase port

        gameState = State.GetInstance()
        stageTypeDB = StageTypeDatabase.GetInstance()
        stageDB = StageDatabase.GetInstance()

        stageTypeID = gameState.GetStageTypeID()
        stageID = gameState.GetStageID()

        rows = []
        if stageTypeID != StageType.NOTORIOUS_HUNT:
            if not ignoreAmount:
                rows.append(cls.RowJson("Battery", gameState.GetBattery()))
            if Lock.IsUnlocked(Lock.DAILIES):
                if gameState.IsEspresso():
                    coffeeText = f"+{Coffee.ESPRESSO} (Espresso)"
                else:
                    coffeeText = f"+{Coffee.SPECIAL} (Special)"
                rows.append(cls.RowJson("Coffee", coffeeText))
        elif not ignoreAmount:
            rows.append(cls.RowJson("Runs", gameState.GetNotoriousRuns()))

        image = ""
        try:
            image = ImageLoader.Get(stageDB.GetImageByIDs(stageTypeID, stageID) + ".png")
        except Exception:
            pass

        return {
            "image": image,
            "heading": stageDB.GetNameByID(stageTypeID, stageID),
            "subheading": stageTypeDB.GetNameByID(stageTypeID),
            "rows": rows,
        }

    @staticmethod
    def RowJson(label, value):
        return {"label": label, "value": str(value)}

    # The single Combat item, created when combat starts and updated in place
    def StartCombat(self):
        self.combatOpen = True
        if self.combatEntry is None:
            self.combatEntry = self.AddItem("nothing", Report.COMBAT)
            self.RefreshCombat()

    # Outpost and manual battles share PostBattle with farming; only farming counts
    def EndCombat(self):
        self.combatOpen = False

    def SetCombatBatteryPerRun(self, battery):
        self.StartCombat()
        self.combatBatteryPerRun = battery

    def AddCombatRun(self):
        if not self.combatOpen:
            return
        self.combatRuns += 1
        self.combatBattery += self.combatBatteryPerRun
        self.RefreshCombat()

    def CombatBatteryRestored(self):
        if not self.combatOpen:
            return
        self.batteryWasRestored = True
        self.RefreshCombat()

    def CombatDied(self, runNumber):
        if not self.combatOpen:
            return
        self.combatDeathRun = runNumber
        self.RefreshCombat()

    def RefreshCombat(self):
        parts = []
        if self.combatRuns > 0:
            parts.append(Report.Runs(self.combatRuns))
            if self.combatBattery > 0:
                parts.append(f"{self.combatBattery} battery")

        status = "done" if self.combatRuns > 0 else "nothing"
        if self.combatDeathRun:
            status = "failed"
            parts.append(f"stopped after 4 tries: the team died on run {self.combatDeathRun}")
        elif self.combatRuns == 0:
            parts.append("no runs done")
        if self.batteryWasRestored:
            parts.append("battery restored")

        self.combatEntry["status"] = status
        self.combatEntry["detail"] = ", ".join(parts)

    def Clear(self):
        super().Clear()
        self.combatEntry = None
        self.combatRuns = 0
        self.combatBattery = 0
        self.combatBatteryPerRun = 0
        self.batteryWasRestored = False
        self.combatDeathRun = 0
        self.combatOpen = False


GlobalReport = Report()
