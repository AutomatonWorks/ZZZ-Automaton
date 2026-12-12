import traceback

from automaton_commons.gui.StatusOverlay import StatusOverlay
from automaton_commons.LibCommon import Click, ClickUntil, SendKey
from automaton_commons.remote.Uninterruptible import Uninterruptible
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.ScreenNav import BackToScreen, IsInScreen, OpenByKey, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.DryRun import DryRun
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.Constants import CombatOptions
from zzz_automaton.hollow_zero.MazeNavigation import MazeNavigation
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.Key import Key
from zzz_automaton.utils.Lock import Lock
from zzz_automaton.utils.Report import GlobalReport, Report


# Do put into the database at some point
class WeeklyMode:
    Enigma = 1
    LostVoid = 2


class HollowZero:
    REWARDS_PER_RUN = 2
    QUIT_TIMEOUT = 30000

    # Before selecting a game mode
    RIGHT_SIDE = PixelDef("", Position.C, AspectRatio.U, "HollowZero.RIGHT_SIDE", {
        Resolution.FHD: [1800, 900, Offset.NONE],
        Resolution.QHD: [2600, 1200, Offset.NONE],
    })
    WITHERED_DOMAIN = PixelDef("0x323232", Position.R, AspectRatio.U, "HollowZero.WITHERED_DOMAIN", {
        Resolution.FHD: [2300, 25, Offset.NONE], Resolution.WUXGA: [2300, 85, Offset.NONE],
        Resolution.QHD: [3100, 34, Offset.NONE], Resolution.WQXGA: [3100, 114, Offset.NONE],
    })
    ZONE_1 = PixelDef("0x78CC00", Position.C, AspectRatio.U, "HollowZero.ZONE_1", {
        Resolution.FHD: [985, 836, Offset.NONE],
        Resolution.QHD: [1328, 1116, Offset.NONE],
    })
    POINTS_2500 = PixelDef("0x141414", Position.C, AspectRatio.U, "HollowZero.POINTS_2500", {
        Resolution.FHD: [2127, 543, Offset.NONE],
        Resolution.QHD: [2858, 721, Offset.NONE],
    })
    GIVE_UP = PixelDef("0xCB0000", Position.R, AspectRatio.U, "HollowZero.GIVE_UP", {
        Resolution.FHD: [2224, 1018, Offset.NONE],
        Resolution.QHD: [2992, 1360, Offset.NONE]
    })
    COMPLETE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "HollowZero.COMPLETE", {
        Resolution.FHD: [2269, 1021, 2275, 1040, Offset.NONE],
        Resolution.QHD: [3145, 1370, Offset.NONE]
    })

    # TODO: Consider moving
    NEXT = PixelDef("", Position.R, AspectRatio.U, "HollowZero.NEXT", {
        Resolution.FHD: [2367, 1028, Offset.NONE],
        Resolution.QHD: [3181, 1371, Offset.NONE],
    })

    @classmethod
    def HasFarmStageUnlocked(cls):
        Logger.Log(" +=+=+ HasFarmStageUnlocked +=+=+ ", LogLevel.DEBUG)
        hasUnlocked = cls.ZONE_1.Wait(2000, 5)
        if not hasUnlocked:
            Logger.Log("Unable to continue. Please clear Withered Domain - Zone 1 on 2500 before running this Macro.", LogLevel.ERROR)
            return False
        Logger.Log("Stage is unlocked and Macro will procede.", LogLevel.VERBOSE)
        return True

    # From anywhere to the Withered Domain stage selection.
    @classmethod
    def NavigateToHZ(cls):
        Logger.Log("NavigateToHZ Start", LogLevel.DEBUG)

        # 1. Comp Navigation to Lost Void (Hollow Zero)
        Logger.Log("Navigating within Compendium to Hollow Zero", LogLevel.VERBOSE)
        loadDelay = 250
        if IsInScreen(Game.PHONE_CIRCLE, 500):
            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 600, 10)
            loadDelay = 10000
        if IsInScreen(Compendium.CLOSE_BUTTON, 250, 10):
            Compendium.ClickOnCombatTab()
            Compendium.ClickOnCompendiumOption(CombatOptions.PERIODIC_CONQUEST)
            Compendium.ClickOnCombatStageType(WeeklyMode.LostVoid)
            Sleep(2500)
            loadDelay = 10000

        # 2. First into Withered Domain
        Logger.Log("Opening Withered Domain", LogLevel.VERBOSE)
        if Back.WaitForBackNormalButton(loadDelay):
            ClickUntil(HollowZero.RIGHT_SIDE, HollowZero.WITHERED_DOMAIN, 500)
        if not IsInScreen(cls.ZONE_1, 2000, 5):
            raise ScreenNavError("Couldn't reach the Hollow Zero stage selection (or Withered Domain - Zone 1 on 2500 is not cleared)")
        Logger.Log("NavigateToHZ End", LogLevel.DEBUG)

    # From the Withered Domain stage selection into the run. Quitting a run comes back here.
    @classmethod
    def SelectHZStage(cls):
        Logger.Log("SelectHZStage Start", LogLevel.DEBUG)

        # 3. Selecting the Stage
        if not cls.HasFarmStageUnlocked():
            return False
        # TODO: Consider adding more waits here if unreliable
        Click(cls.ZONE_1, 500)
        Click(cls.POINTS_2500, 1000)
        Click(cls.NEXT, 500)

        # TODO: Consider adding a way to check for the selected "Team"
        Logger.Log("Deploying team.", LogLevel.VERBOSE)
        DryRun.End("deploy into a Withered Domain run", cls.NEXT)
        Click(cls.NEXT, 1000)  # Clicks on Deploy
        Confirm.OPTIONS_2.Click(300)

        Logger.Log("SelectHZStage End", LogLevel.DEBUG)
        return True

    # `runs` 0 keeps going until something fails.
    @classmethod
    def Run(cls, runs=0, withEndScreen=True):
        Logger.Log("+=+=+ HollowZero.Run +=+=+", LogLevel.DEBUG)
        done = 0
        alreadyLocked = False
        try:
            if Lock.IsLocked(Lock.HOLLOW_ZERO):
                alreadyLocked = True
                Logger.Log("Hollow Zero rewards are already capped this week, nothing to farm.", LogLevel.INFO)
                GlobalReport.AddItem("locked", Report.HOLLOW_ZERO, Report.HOLLOW_ZERO_CAPPED)
                return False
            StatusOverlay.Step("Navigating to Hollow Zero")
            cls.NavigateToHZ()
            while (not runs) or (done < runs):
                MazeNavigation.stepPrefix = f"Run {done + 1}: "
                # a killed game reopens asking to resume the run: only from the stage selection is it safe
                with Uninterruptible(f"Hollow Zero run {done + 1}"):
                    StatusOverlay.Step(MazeNavigation.stepPrefix + "Selecting stage")
                    if not cls.SelectHZStage():
                        GlobalReport.AddItem("failed", Report.HOLLOW_ZERO, Report.Runs(done) + ", stage selection failed")
                        return False
                    StatusOverlay.Step(MazeNavigation.stepPrefix + "In the maze")
                    if not MazeNavigation.Run(False, cls.REWARDS_PER_RUN):
                        GlobalReport.AddItem("failed", Report.HOLLOW_ZERO, Report.Runs(done) + f", run {done + 1} failed")
                        return False
                    StatusOverlay.Step(MazeNavigation.stepPrefix + "Leaving")
                    if not cls.QuitRun():
                        GlobalReport.AddItem("failed", Report.HOLLOW_ZERO, Report.Runs(done) + f", leaving run {done + 1} failed")
                        return False
                if MazeNavigation.rewardsCapped:
                    Lock.UpdateLock(Lock.HOLLOW_ZERO)
                    Logger.Log(f"Hollow Zero rewards capped for the week, stopping after {done} runs.", LogLevel.INFO)
                    GlobalReport.AddItem("locked" if (done == 0) else "done", Report.HOLLOW_ZERO,
                                          ("" if (done == 0) else Report.Runs(done) + ", ") + Report.HOLLOW_ZERO_CAPPED)
                    return True
                done += 1
                Logger.Log(f"Hollow Zero run {done} done", LogLevel.INFO)
            GlobalReport.AddItem("done", Report.HOLLOW_ZERO, Report.Runs(done))
            return True
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
            return False
        finally:
            if alreadyLocked:
                if withEndScreen:
                    Game.EndScreen()
                    GlobalReport.EndReport()
            else:
                try:
                    BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 400)
                except ScreenNavError as navErr:
                    GlobalReport.AddError(navErr)
                if withEndScreen:
                    Game.EndScreen()
                    GlobalReport.EndReport()

    @classmethod
    def QuitRun(cls):
        Logger.Log("+=+=+ HollowZero.QuitRun +=+=+", LogLevel.DEBUG)
        SendKey("Esc")
        cls.GIVE_UP.Click(10000)
        Confirm.OPTIONS_2.Click(10000)
        start = TickCount()
        deadline = start + cls.QUIT_TIMEOUT
        completeClicks = 0
        while TickCount() < deadline:
            if cls.ZONE_1.Wait(300, 5, False):
                Logger.Log(f"Stage selection back after {TickCount() - start} ms and {completeClicks} Complete clicks", LogLevel.DEBUG)
                return True
            if cls.COMPLETE.Wait(300, 0, False):
                completeClicks += 1
                Logger.Log(f"Complete click {completeClicks} at {TickCount() - start} ms", LogLevel.DEBUG)
                cls.COMPLETE.Click(50, 0, 500)
        Logger.Log("The stage selection did not come back after leaving the run.", LogLevel.ERROR)
        return False
