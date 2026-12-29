from automaton_commons.i18n.Locale import Locale, LocaleText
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

    DAILIES = LocaleText("report.dailies")
    COFFEE = LocaleText("report.coffee")
    BATTLEPASS = LocaleText("report.battlepass")
    EMAIL = LocaleText("report.email")
    TEMPLE = LocaleText("report.temple")
    RIDU = LocaleText("report.ridu")
    NOTOHUNT = LocaleText("report.notohunt")
    SHIYU_DEFENSE = LocaleText("report.shiyu_defense")
    DEADLY_ASSAULT = LocaleText("report.deadly_assault")
    HOLLOW_ZERO = LocaleText("report.hollow_zero")
    OUTPOSTS = LocaleText("report.outposts")
    OUTPOST_REWARDS = LocaleText("report.outpost_rewards")
    COMBAT = LocaleText("report.combat")
    MACRO = LocaleText("report.macro")

    ALREADY_CLAIMED = LocaleText("report.already_claimed")
    NOTHING_TO_CLAIM = LocaleText("report.nothing_to_claim")
    BATTERY_FULL = LocaleText("report.battery_full")
    DAILIES_NOT_FULL = LocaleText("report.dailies_not_full")
    WHEEL_NOT_OPENED = LocaleText("report.wheel_not_opened")
    MAIL_NOT_OPENED = LocaleText("report.mail_not_opened")
    CITY_NOT_SHOWN = LocaleText("report.city_not_shown")
    BP_NOT_OPENED = LocaleText("report.bp_not_opened")
    RIDU_NOT_OPENED = LocaleText("report.ridu_not_opened")
    BP_TAB_NOT_OPENED = LocaleText("report.bp_tab_not_opened")
    ENDGAME_NOT_OPENED = LocaleText("report.endgame_not_opened")
    TEMPLE_UNAVAILABLE = LocaleText("report.temple_unavailable")
    NO_TEAM = LocaleText("report.no_team")
    HOLLOW_ZERO_CAPPED = LocaleText("report.hollow_zero_capped")
    HOLLOW_ZERO_NOT_CLEARED = LocaleText("report.hollow_zero_not_cleared")
    HOLLOW_ZERO_NOT_ONE_AGENT = LocaleText("report.hollow_zero_not_one_agent")
    HOLLOW_ZERO_NOT_LEADER = LocaleText("report.hollow_zero_not_leader")
    HOLLOW_ZERO_NOBODY_CHOSE = LocaleText("report.hollow_zero_nobody_chose")
    HOLLOW_ZERO_DEPLOYED_BY_HAND = LocaleText("report.hollow_zero_deployed_by_hand")
    HOLLOW_ZERO_LEFT = LocaleText("report.hollow_zero_left")
    OUTPOST_REWARD_NOT_CLAIMED = LocaleText("report.outpost_reward_not_claimed")
    OUTPOSTS_CAPPED = LocaleText("report.outposts_capped")
    OUTPOSTS_LOCKED = LocaleText("report.outposts_locked")
    OUTPOSTS_GAVE_UP = LocaleText("report.outposts_gave_up")
    OUTPOSTS_NONE_JOINED = LocaleText("report.outposts_none_joined")

    DAILIES_ENERGY = LocaleText("report.dailies_energy")
    DAILIES_ENERGY_PRESET = LocaleText("report.dailies_energy_preset")
    DAILIES_ONLY = LocaleText("report.dailies_only")
    ENTER_GAME = LocaleText("report.enter_game")

    @staticmethod
    def Runs(amount):
        return Locale.Get("report.run_count_one" if (amount == 1) else "report.run_count").replace("{n}", str(amount))

    @staticmethod
    def HollowZeroAgentNotEnabled(name):
        return Locale.Get("report.hollow_zero_agent_not_enabled").replace("{name}", name)

    @staticmethod
    def HollowZeroAgentUnknown(nameRead):
        return Locale.Get("report.hollow_zero_agent_unknown").replace("{name}", nameRead)

    @staticmethod
    def HollowZeroRunFailed(run):
        return Locale.Get("report.hollow_zero_run_failed").replace("{n}", str(run))

    @staticmethod
    def HollowZeroLeavingFailed(run):
        return Locale.Get("report.hollow_zero_leaving_failed").replace("{n}", str(run))

    @staticmethod
    def Commissions(amount):
        text = Locale.Get("report.commission_count_one" if (amount == 1) else "report.commission_count")
        return text.replace("{n}", str(amount))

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
                rows.append(cls.RowJson(Locale.Get("gui.stage_select.energy"), gameState.GetBattery()))
            if Lock.IsUnlocked(Lock.DAILIES):
                if gameState.IsEspresso():
                    coffeeText = f"+{Coffee.ESPRESSO} ({Locale.Get('coffee.espresso')})"
                else:
                    coffeeText = f"+{Coffee.SPECIAL} ({Locale.Get('coffee.special')})"
                rows.append(cls.RowJson(cls.COFFEE, coffeeText))
        elif not ignoreAmount:
            rows.append(cls.RowJson(Locale.Get("gui.stage_select.runs"), gameState.GetNotoriousRuns()))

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
                parts.append(Locale.Get("report.battery_spent").replace("{n}", str(self.combatBattery)))

        status = "done" if self.combatRuns > 0 else "nothing"
        if self.combatDeathRun:
            status = "failed"
            parts.append(Locale.Get("report.combat_died").replace("{n}", str(self.combatDeathRun)))
        elif self.combatRuns == 0:
            parts.append(Locale.Get("report.no_runs"))
        if self.batteryWasRestored:
            parts.append(Locale.Get("report.battery_restored"))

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
