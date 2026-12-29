import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import RunEndAction
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, ScreenNavError
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.OutpostRewards import OutpostRewards
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

# Commissions that fail in a row before the board is left: the same one may come up again
MAX_FAILURES = 3


class OutpostSuite:
    def __init__(self) -> None:
        self.lockWeekly = IniValidator.ValidateBool(AccountSettings.Read("OutpostLockWeekly", 0))
        self.maxCommissions = IniValidator.ValidateNumberOption(AccountSettings.Read("OutpostMaxCommissions", 50), 999, 0)
        self.endAction = self.EndAction()
        self.rewards = OutpostRewards()
        self.commissionsDone = 0
        self.weeklyCapped = False
        self.noCommissionsLeft = False
        self.gaveUp = False
        self.failuresInARow = 0

    # The weekly lock means nothing happens afterwards, whatever is saved: the account form greys the choice out then
    @staticmethod
    def EndAction() -> int:
        if IniValidator.ValidateBool(AccountSettings.Read("OutpostLockWeekly", 0)):
            return 0
        return IniValidator.ValidateNumberOption(AccountSettings.Read("OutpostEndAction", 0), 4, 0)

    # Without commissions only the end of the run is left: end screen, report and end action
    @classmethod
    def Run(cls, withCommissions: bool = True) -> None:
        Logger.Log("--------------------------------OutpostSuite--------------------------------", LogLevel.INFO)
        suite = cls()
        try:
            if withCommissions:
                suite._Run()
            else:
                Logger.Log("Commissions are turned off for this account.", LogLevel.INFO)
                suite._Close()
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen("error")
            GlobalReport.AddError(e)
            GlobalReport.EndReport()

    def _Run(self) -> None:
        locked = self.lockWeekly and Lock.IsLocked(Lock.OUTPOSTS)
        if self.lockWeekly:
            StatusOverlay.SetLock("Weekly lock: " + ("locked" if locked else "open"))

        self.rewards.ClaimPending()
        if locked:
            Logger.Log("Outpost weekly cap already reached, nothing to do until the weekly reset.", LogLevel.INFO)
            self._EndWithoutFarming("locked", Report.OUTPOSTS_LOCKED)
            return

        if not BattleMaster.HasTeam(BattleMaster.PRESET):
            Logger.Log("No default team on this account, skipping the outposts.", LogLevel.INFO)
            GlobalReport.AddItem("nothing", Report.OUTPOSTS, Report.NO_TEAM)
            self.rewards.AddToReport()
            self._Close()
            return

        Outposts.OpenIntelBoard()
        if not Outposts.IsInIntelBoard():
            return
        # The Filters will not be reset after completing any type of commission
        if not Outposts.OpenAndFilterIntelBoard():
            self._EndWithoutFarming("failed", Report.OUTPOSTS_NONE_JOINED)
            return

        self._FarmBoard()
        self._Finish()

    def _EndWithoutFarming(self, status: str, detail: str) -> None:
        GlobalReport.AddItem(status, Report.OUTPOSTS, detail)
        self.rewards.AddToReport()
        BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
        Game.EndScreen()
        GlobalReport.EndReport()

    def _FarmBoard(self) -> None:
        Outposts.ResetCommissions()  # You have to reset twice for the board to actually reset. Probably a game bug.
        Sleep(200)

        Outposts.State.WEEKLY_CAPPED = False
        iteration = 0
        while Outposts.IsInIntelBoard():
            iteration += 1
            Logger.Log(f"=============== Starting iteration {iteration} !!!!", LogLevel.INFO)
            StatusOverlay.Step(Locale.Get("step.commission").replace("{n}", str(self.commissionsDone + 1)))
            if not self._TakeNextCommission():
                break
            Logger.Log(f"==== Finishing iteration {iteration} and resetting available commissions", LogLevel.INFO)
            Sleep(500)
            Outposts.BackToIntelBoard(10, 1000)
            if self.noCommissionsLeft:
                break
            self.rewards.ClaimPending()

    # False when the run ends here
    def _TakeNextCommission(self) -> bool:
        Outposts.ResetCommissions()
        if not Outposts.ClickOnFirstCommission():
            Logger.Log("No commissions left", LogLevel.INFO)
            self.noCommissionsLeft = True
            return True

        Sleep(250)
        # If no enemy was detected via OCR, proceed along via default settings
        stage = Outposts.DetectEnemy() or Outposts.CreateDefaultStage()
        outcome = Outposts.TakeCommission(stage, self.commissionsDone + 1)
        if outcome == Outposts.CommissionOutcome.NOT_ACCEPTED:
            Logger.Log("No commission found or got an error screen.", LogLevel.WARN)
            Outposts.OpenAndFilterIntelBoard()
            return True
        if outcome == Outposts.CommissionOutcome.DRY_RUN:
            return False
        if outcome == Outposts.CommissionOutcome.GAVE_UP:
            Logger.Log("The team gave up on the commission, stopping the outposts.", LogLevel.WARN)
            self.gaveUp = True
            return False
        if outcome == Outposts.CommissionOutcome.FAILED:
            self.failuresInARow += 1
            Logger.Log(f"The commission failed ({self.failuresInARow}/{MAX_FAILURES}), not counted.", LogLevel.WARN)
            return (self.failuresInARow < MAX_FAILURES) and (not self._IsLimitReached())

        self.failuresInARow = 0
        self.commissionsDone += 1
        return not self._IsLimitReached()

    def _IsLimitReached(self) -> bool:
        # ClaimCommissionReward usually closed it already; only look again when it did not
        if not Outposts.State.WEEKLY_CAPPED:
            Outposts.DismissWeeklyCapPopup()
        if Outposts.State.WEEKLY_CAPPED:
            Outposts.State.WEEKLY_CAPPED = False
            if self.lockWeekly:
                Lock.UpdateLock(Lock.OUTPOSTS)
                Logger.Log(f"Outpost weekly cap reached after {self.commissionsDone} commissions, locked until the weekly reset.",
                           LogLevel.INFO)
                self.weeklyCapped = True
                return True
        if (not self.lockWeekly) and self.maxCommissions and (self.commissionsDone >= self.maxCommissions):
            Logger.Log(f"Outpost commission limit of {self.maxCommissions} reached.", LogLevel.INFO)
            return True
        return False

    # Every way out of the board closes the same way: rewards, report, end screen, end action
    def _Finish(self) -> None:
        self.rewards.ClaimPending()
        self._AddToReport()
        self._Close()

    def _Close(self) -> None:
        # A screen the way back does not know still ends the run, so the end action runs unattended
        try:
            BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
        except ScreenNavError as navErr:
            GlobalReport.AddError(navErr)
        Game.EndScreen()
        GlobalReport.EndReport()
        if RemoteRuns.IsRemoteRun():
            Logger.Log("Outpost end action skipped: the manager's finish action applies", LogLevel.INFO)
        elif RemoteRuns.IsFollowed():
            Logger.Log("Outpost end action skipped: another account follows", LogLevel.INFO)
        elif not DryRun.Skip("the outposts end action"):
            RunEndAction(self.endAction)

    def _AddToReport(self) -> None:
        commissions = Report.Commissions(self.commissionsDone)
        if self.gaveUp:
            GlobalReport.AddItem("failed", Report.OUTPOSTS, commissions + ", " + Report.OUTPOSTS_GAVE_UP)
        elif self.failuresInARow >= MAX_FAILURES:
            reason = str(Report.OUTPOSTS_FAILED).replace("{n}", str(MAX_FAILURES))
            GlobalReport.AddItem("failed", Report.OUTPOSTS, commissions + ", " + reason)
        elif self.weeklyCapped:
            GlobalReport.AddItem("done", Report.OUTPOSTS, commissions + ", " + Report.OUTPOSTS_CAPPED)
        else:
            GlobalReport.AddItem("done" if (self.commissionsDone > 0) else "nothing", Report.OUTPOSTS, commissions)
        self.rewards.AddToReport()
