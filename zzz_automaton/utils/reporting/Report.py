from automaton_commons.utils.reporting.ReportCore import ReportCore
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from zzz_automaton.Constants import Coffee
from zzz_automaton.types.State import State
from zzz_automaton.utils.locks.Lock import Lock


class Report(ReportCore):
    def __init__(self):
        super().__init__()
        self.combatEntry = None
        self.combatRuns = 0
        self.combatBattery = 0
        self.combatBatteryPerRun = 0
        self.batteryWasRestored = False
        self.combatDeathRun = 0
        self.combatOpen = False

    DAILIES = "Dailies"
    COFFEE = "Coffee"
    BATTLEPASS = "BattlePass"
    EMAIL = "E-Mail"
    TEMPLE = "Temple"
    RIDU = "Ridu Weekly"
    NOTOHUNT = "Notorious Hunt rewards"
    SHIYU_DEFENSE = "Shiyu Defense rewards"
    DEADLY_ASSAULT = "Deadly Assault rewards"
    HOLLOW_ZERO = "Hollow Zero"
    OUTPOSTS = "Outposts"
    OUTPOST_REWARDS = "Outpost rewards"
    COMBAT = "Combat"
    MACRO = "Macro"

    ALREADY_CLAIMED = "already claimed"
    NOTHING_TO_CLAIM = "nothing to claim"
    BATTERY_FULL = "the battery is full, spend some and run it again"
    DAILIES_NOT_FULL = "the 400 points were not reached"
    WHEEL_NOT_OPENED = "the shortcut wheel did not open"
    MAIL_NOT_OPENED = "the mail screen did not open"
    CITY_NOT_SHOWN = "the city screen did not show up"
    BP_NOT_OPENED = "its menu did not open"
    RIDU_NOT_OPENED = "its screen did not open"
    BP_TAB_NOT_OPENED = "one of its tabs did not open"
    ENDGAME_NOT_OPENED = "its compendium page did not open"
    TEMPLE_UNAVAILABLE = "not available yet on this account: Auto Temple administration was turned off"
    HOLLOW_ZERO_CAPPED = "weekly rewards claimed"
    HOLLOW_ZERO_NOT_CLEARED = "Zone 1 on 2500 is not cleared and the quick completion did not go through (no Service Card?)"
    HOLLOW_ZERO_NOT_ONE_AGENT = "select only one agent in the Withered Domain squad"
    HOLLOW_ZERO_NOT_LEADER = "put your agent in the Leader slot of the Withered Domain squad"
    HOLLOW_ZERO_NOBODY_CHOSE = "nobody chose a supported agent in 5 minutes"
    HOLLOW_ZERO_DEPLOYED_BY_HAND = "stopped, you deployed a squad that Hollow Zero can't use"
    HOLLOW_ZERO_LEFT = "stopped, you went back to the city"
    OUTPOST_REWARD_NOT_CLAIMED = "a reward could not be claimed"
    OUTPOSTS_CAPPED = "weekly cap reached"
    OUTPOSTS_LOCKED = "weekly cap already reached"
    OUTPOSTS_GAVE_UP = "stopped after 4 tries: the team died"
    OUTPOSTS_NONE_JOINED = "no outposts joined: join one on the Inter-Knot to get commissions"

    DAILIES_ENERGY = "Do dailies and battery"
    DAILIES_ENERGY_PRESET = "Do preset stage"
    DAILIES_ONLY = "Do dailies"

    @staticmethod
    def Runs(amount):
        return f"{amount} " + ("run" if amount == 1 else "runs")

    @staticmethod
    def HollowZeroAgentNotEnabled(name):
        return (f"select another agent in the Withered Domain squad, '{name}' is not enabled in "
                f"\"Account settings \u2192 Hollow Zero agents\"")

    @staticmethod
    def HollowZeroAgentUnknown(nameRead):
        return f"select another agent in the Withered Domain squad, '{nameRead}' was not recognized"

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
