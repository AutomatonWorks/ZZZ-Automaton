from automaton_commons.LibCommon import Click, ClickWhile, SendKey
from automaton_commons.remote import Uninterruptible
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import SetTimer, Sleep, TickCount
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.Constants import CombatStatus, Vector
from zzz_automaton.screen.GameLabel import GameLabel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Navigation import Confirm, FindAndClick
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck
from zzz_automaton.utils.reporting.Report import GlobalReport

# ========================================================
# Logic battle UI functions to control the flow of battles
# ========================================================
deathCounter = 0
restartCounter = 0


class PostBattle:
    CLICK_WAIT = 100
    RETREAT_RESULT_TIMEOUT = 10000
    # the results screen takes clicks only once its buttons finish sliding in
    LEAVE_RESULT_RETRY_MS = 1000
    LEAVE_RESULT_TIMEOUT = 10000
    RESULT_BACK_TIMEOUT = 10000
    DIALOG_CHECK_MS = 50
    # the game allows 3 rewinds; the death after them retreats
    MAX_RETRIES = 3

    # Generic Points and buttons
    COMPLETED = PixelDef("",          Position.R, AspectRatio.U, "PostBattle.COMPLETED", {
        Resolution.FHD: [2368, 1030, Offset.NONE],
        Resolution.QHD: [3182, 1373, Offset.NONE]
    })
    CONTINUE = PixelDef("",          Position.R, AspectRatio.U, "PostBattle.CONTINUE", {
        Resolution.FHD: [2058, 1030, Offset.NONE],
        Resolution.QHD: [2765, 1373, Offset.NONE]
    })
    RESULT_SCREEN = PixelDef("0xFFC300",  Position.L, AspectRatio.U, "PostBattle.RESULT_SCREEN", {
        Resolution.FHD: [184, 631, Offset.NONE],
        Resolution.QHD: [247, 841, Offset.NONE]
    })
    # On a letter of the "Gesamtzeit" label
    RESULT_SCREEN_DE = PixelDef("0xFFC300",  Position.L, AspectRatio.U, "PostBattle.RESULT_SCREEN_DE", {
        Resolution.FHD: [189, 635, 194, 643, Offset.NONE],
        Resolution.QHD: [253, 847, 257, 857, Offset.NONE]
    })
    EXIT_BUTTON = PixelDef("",          Position.R, AspectRatio.U, "PostBattle.EXIT_BUTTON", {
        Resolution.FHD: [2400, 1030, Offset.NONE],
        Resolution.QHD: [3225, 1373, Offset.NONE]
    })

    # Battle Trial specific stuff
    BATTLE_TRIAL_RESULT = PixelDef("0xFFC300",  Position.L, AspectRatio.U, "PostBattle.BATTLE_TRIAL_RESULT", {
        Resolution.FHD: [186, 493, Offset.NONE],
        Resolution.QHD: [247, 656, Offset.NONE]
    })
    BATTLE_TRIAL_RESULT_DE = PixelDef("0xFFC300",  Position.L, AspectRatio.U, "PostBattle.BATTLE_TRIAL_RESULT_DE", {
        Resolution.FHD: [189, 497, 194, 505, Offset.NONE],
        Resolution.QHD: [253, 662, 257, 672, Offset.NONE]
    })
    NEXT_FLOOR = PixelDef("",          Position.R, AspectRatio.U, "PostBattle.NEXT_FLOOR", {
        Resolution.FHD: [2368, 1030, Offset.NONE],
        Resolution.QHD: [3182, 1373, Offset.NONE]
    })
    PAUSE = PixelDef("",          Position.R, AspectRatio.U, "PostBattle.PAUSE", {
        Resolution.FHD: [2058, 1030, Offset.NONE],
        Resolution.QHD: [2765, 1373, Offset.NONE]
    })
    RESTART = PixelDef("",            Position.R, AspectRatio.U, "PostBattle.RESTART", {
        Resolution.FHD: [1707, 1032, Offset.NONE],
        Resolution.QHD: [2270, 1373, Offset.NONE]
    })
    TECHNIQUE_DETAILS = PixelDef("",            Position.R, AspectRatio.U, "PostBattle.TECHNIQUE_DETAILS", {
        Resolution.FHD: [1353, 1032, Offset.NONE],
        Resolution.QHD: [1800, 1373, Offset.NONE]
    })
    NO_DAMAGE_RUN = PixelDef("0xFFAF2A",  Position.C, AspectRatio.U, "PostBattle.NO_DAMAGE_RUN", {
        Resolution.FHD: [1184, 735, Offset.NONE],
        Resolution.QHD: [1575, 978, Offset.NONE]
    })

    class Defeat:
        RETREAT = PixelDef("",          Position.C, AspectRatio.U, "Defeat.RETREAT", {
            Resolution.FHD: [ 950, 888, Offset.NONE],
            Resolution.QHD: [1277, 1184, Offset.NONE]
        })
        REWIND = PixelDef("0x00CC0D",  Position.C, AspectRatio.U, "Defeat.REWIND", {
            Resolution.FHD: [1160, 870, Offset.NONE],
            Resolution.QHD: [1559, 1160, Offset.NONE]
        })
        REPLAY = PixelDef("0xFF5D00",  Position.C, AspectRatio.U, "Defeat.REPLAY", {
            Resolution.FHD: [1150, 882, Offset.NONE],
            Resolution.QHD: [1545, 1176, Offset.NONE]
        })

    # ========================================================
    # Post battle functions
    # ========================================================

    @classmethod
    def ResultScreen(cls) -> PixelDef:
        return GameLabel(cls.RESULT_SCREEN, cls.RESULT_SCREEN_DE)

    @classmethod
    def BattleTrialResult(cls) -> PixelDef:
        return GameLabel(cls.BATTLE_TRIAL_RESULT, cls.BATTLE_TRIAL_RESULT_DE)

    @classmethod
    def EndBattle(cls, totalRuns, currentRun):
        global deathCounter

        Logger.Log("+=+=+ EndBattle +=+=+", LogLevel.DEBUG)
        # Check if we are in the result screen
        if cls.ResultScreen().Wait(75, 0, LoggerModule.LOG_WAIT):
            Logger.Log(f"--- Battle {currentRun}/{totalRuns} Completed", LogLevel.INFO)
            deathCounter = 0
            # Disable battle timer
            SetTimer(BattleMaster.GetMainLoopFn(), 0)
            # if the current amount of runs is lower than the total, we continue the battle
            # otherwise end the battle
            Sleep(250)
            if (totalRuns > currentRun) and Uninterruptible.IsHeld():
                Logger.Log(f"--- Run time limit reached: stopping after battle {currentRun}/{totalRuns}", LogLevel.WARN)
                cls.LeaveResultScreen(cls.COMPLETED)
                GlobalReport.AddCombatRun()
                return CombatStatus.BATTLE_STOPPED
            if totalRuns > currentRun:
                Logger.Log("--- Continuing to next battle", LogLevel.INFO)
                cls.ContinueToNextRun()

                GlobalReport.AddCombatRun()
                restoreBattery = BatteryCheck.ResolveRestore(cls.ContinueToNextRun)
                if restoreBattery == 2:
                    # the results screen takes a moment to show again from under the cancelled dialog
                    if not cls.ResultScreen().Wait(cls.RESULT_BACK_TIMEOUT, 0, LoggerModule.LOG_WAIT):
                        Logger.Log("The results screen did not come back after cancelling the restore", LogLevel.ERROR)
                    cls.LeaveResultScreen(cls.COMPLETED)
                    return CombatStatus.BATTLE_COMPLETED
                return CombatStatus.BATTLE_CONTINUE
            else:
                Logger.Log("--- All battles completed, exiting", LogLevel.INFO)
                cls.LeaveResultScreen(cls.COMPLETED)
                GlobalReport.AddCombatRun()
                return CombatStatus.BATTLE_COMPLETED

    @classmethod
    def LeaveResultScreen(cls, button):
        ClickWhile(button, cls.ResultScreen(), 100, 0, cls.LEAVE_RESULT_TIMEOUT, cls.CLICK_WAIT, cls.LEAVE_RESULT_RETRY_MS)

    @classmethod
    def EndBattleTrialBattle(cls, index):
        global restartCounter
        gameState = State.GetInstance()  # noqa: F841  kept from the AHK, unused there too

        Logger.Log("+=+=+ EndBattleTrialBattle +=+=+", LogLevel.DEBUG)
        # Check if we are in the result screen
        if cls.BattleTrialResult().Wait(75, 0, LoggerModule.LOG_WAIT):
            Logger.Log(f"--- Battle {index} Completed", LogLevel.INFO)
            # Disable battle timer
            # SetTimer(BattleMaster.get_main_loop_fn(), 0)
            # if the current amount of runs is lower than the total, we continue the battle
            # otherwise end the battle
            Sleep(250)
            Click(cls.TECHNIQUE_DETAILS)
            result = cls.NO_DAMAGE_RUN.Wait(300, 0, LoggerModule.LOG_WAIT)
            Sleep(500)
            SendKey("Esc")
            cls.BattleTrialResult().Wait(301, 0, LoggerModule.LOG_WAIT)

            if result:
                Logger.Log("--- Perfect battle! Continuing to next battle", LogLevel.INFO)
                Click(cls.NEXT_FLOOR, cls.CLICK_WAIT)
                restartCounter = 0
                return CombatStatus.BATTLE_CONTINUE
            else:
                restartCounter += 1
                if restartCounter < 4:
                    Logger.Log("--- Got hit! Retrying battle", LogLevel.INFO)
                    Click(cls.RESTART, cls.CLICK_WAIT)
                    return CombatStatus.BATTLE_TRIAL_RESTART
                else:
                    Logger.Log("--- Retried too many times and stopping now", LogLevel.WARN)
                    Click(cls.PAUSE, cls.CLICK_WAIT)
                    restartCounter = 0
                    return CombatStatus.BATTLE_TRIAL_PAUSE

    @classmethod
    def IsConfirmDialogShown(cls):
        # both buttons of a dialog must show: a lone green pixel can belong to the result screen
        twoOptions = Confirm.OPTIONS_2.Wait(cls.DIALOG_CHECK_MS, 0, False) and Confirm.OPTIONS_2_CANCEL.Wait(cls.DIALOG_CHECK_MS, 0, False)
        threeOptions = Confirm.OPTIONS_3_2.Wait(cls.DIALOG_CHECK_MS, 0, False) and Confirm.OPTIONS_3_3.Wait(cls.DIALOG_CHECK_MS, 0, False)
        return bool(twoOptions or threeOptions)

    # A click that lands before the buttons settle, or on a reward tile (which opens its detail popup),
    # leaves the result screen up: click Continue again until it is gone. Stops without clicking
    # again once a dialog covers it, since a blind click would answer that dialog.
    @classmethod
    def ClickContinueUntilLeft(cls, notoriousHunt):
        start = TickCount()
        while True:
            Click(cls.CONTINUE, cls.CLICK_WAIT)
            Sleep(cls.LEAVE_RESULT_RETRY_MS)
            if not cls.ResultScreen().Wait(100, 0, LoggerModule.LOG_WAIT):
                return
            if BatteryCheck.IsRestoreDialogShown() or (notoriousHunt and cls.IsConfirmDialogShown()):
                return
            if (TickCount() - start) >= cls.LEAVE_RESULT_TIMEOUT:
                raise RuntimeError(f"PostBattle.RESULT_SCREEN still present after {cls.LEAVE_RESULT_TIMEOUT} ms of clicking on -> PostBattle.CONTINUE!")

    @classmethod
    def ContinueToNextRun(cls):
        notoriousHunt = (State.GetInstance().GetStageTypeID() == StageType.NOTORIOUS_HUNT)
        cls.ClickContinueUntilLeft(notoriousHunt)
        if not notoriousHunt:
            return
        # the restore dialog's Confirm sits inside the 2-options search strip: clicking it blind
        # restores from the game's preselected Backup Battery Charge instead of the refill budget
        if BatteryCheck.IsRestoreDialogShown():
            return
        # When there are free tries left it will click to confirm
        Confirm.OPTIONS_2.Click(300)
        # When there are no more free tries left, it will change to pursuit
        cls.ClickOnPursuit()

    @staticmethod
    def ClickOnPursuit():
        Logger.Log("+=+=+ ClickOnPursuit +=+=+", LogLevel.INFO)

        # Default: Will click on Pursuit
        FindAndClick(Confirm.OPTIONS_3_3, Vector.Y)

        # Optional: Can enable more No Reward Runs with this
        # FindAndClick(Confirm.OPTIONS_3_2, Vector.Y)

    # stopsRun: the macro ends after this battle gives up (outposts) instead of carrying on with its next step
    @classmethod
    def KilledInAction(cls, stopsRun=False):
        global deathCounter
        Logger.Log("+=+=+ KilledInAction +=+=+", LogLevel.DEBUG)
        # Check for the rewind or retry buttons after you die.
        if cls.Defeat.REWIND.Wait(75, 0, LoggerModule.LOG_WAIT) or cls.Defeat.REPLAY.Wait(75, 0, LoggerModule.LOG_WAIT):
            deathCounter += 1
            if deathCounter > cls.MAX_RETRIES:
                Logger.Log("Defeated: retreating and stopping" if stopsRun else "Defeated: retreating", LogLevel.WARN)
                Click(cls.Defeat.RETREAT)
                deathCounter = 0
                # Retreat opens the challenge results screen: leave it without counting a run
                if cls.ResultScreen().Wait(cls.RETREAT_RESULT_TIMEOUT, 0, LoggerModule.LOG_WAIT):
                    cls.LeaveResultScreen(cls.EXIT_BUTTON)
                else:
                    Logger.Log("The results screen did not show up after retreating", LogLevel.WARN)
                return CombatStatus.KIA_GIVE_UP
            else:
                Logger.Log(f"Defeated: retry {deathCounter}/{cls.MAX_RETRIES}", LogLevel.WARN)
                Click(cls.Defeat.REWIND)
                return CombatStatus.KIA_RETRY
