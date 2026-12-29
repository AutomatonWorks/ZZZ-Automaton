import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, ClickUntil, ClickWhile, SendKey, SendKeyUntil
from automaton_commons.remote.Uninterruptible import Uninterruptible
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen, OpenByKey, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import AllOf, AnyOf, Sleep, TickCount
from zzz_automaton.Constants import CombatOptions
from zzz_automaton.hollow_zero.HollowZeroAgentWait import HollowZeroAgentWait
from zzz_automaton.hollow_zero.HollowZeroSquad import HollowZeroSquad
from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.maze.MazeVisionWalk import MazeVisionWalk
from zzz_automaton.screen.GameLabel import GameLabel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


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
    # Zone 01 badge on the Withered Domain map: its colour does not depend on the stages cleared
    STAGE_MAP = PixelDef("0x7B38D2", Position.C, AspectRatio.U, "HollowZero.STAGE_MAP", {
        Resolution.FHD: [988, 698, Offset.NONE],
        Resolution.QHD: [1328, 930, Offset.NONE],
    })
    ZONE_1 = PixelDef("", Position.C, AspectRatio.U, "HollowZero.ZONE_1", {
        Resolution.FHD: [985, 836, Offset.NONE],
        Resolution.QHD: [1328, 1116, Offset.NONE],
    })
    # A spot of the row where the map has nothing to click, in case it is still up
    POINTS_2500 = PixelDef("", Position.R, AspectRatio.U, "HollowZero.POINTS_2500", {
        Resolution.FHD: [2270, 543, Offset.NONE],
        Resolution.QHD: [3050, 721, Offset.NONE],
    })
    # Ring around the row once picked, it pulses between 0x93BC00 and 0xFCDD00
    POINTS_2500_SELECTED = PixelDef("0xC8CC00", Position.R, AspectRatio.U, "HollowZero.POINTS_2500_SELECTED", {
        Resolution.FHD: [2128, 466, Offset.NONE],
        Resolution.QHD: [2838, 622, Offset.NONE],
    })
    SELECTED_VARIATION = 58
    # The "2500" digits are green once the stage is cleared (or quick completed) and grey before; confirms a quick completion
    POINTS_2500_CLEARED = PixelDef("0xB9EF01", Position.R, AspectRatio.U, "HollowZero.POINTS_2500_CLEARED", {
        Resolution.FHD: [2314, 518, 2441, 533, Offset.NONE],
        Resolution.QHD: [3110, 690, 3280, 710, Offset.NONE],
    })
    CLEARED_VARIATION = 40
    # Bottom-bar label: white while the stage can be quick completed, grey once cleared
    QUICK_COMPLETE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "HollowZero.QUICK_COMPLETE", {
        Resolution.FHD: [1771, 1024, 1920, 1035, Offset.NONE],
        Resolution.QHD: [2380, 1365, 2580, 1380, Offset.NONE],
    })
    # Close button of the Quick Complete popup, and its own Quick Complete button
    QUICK_COMPLETE_POPUP = PixelDef("0xC01C00", Position.C, AspectRatio.U, "HollowZero.QUICK_COMPLETE_POPUP", {
        Resolution.FHD: [1633, 289, 1693, 326, Offset.NONE],
        Resolution.QHD: [2195, 385, 2275, 435, Offset.NONE],
    })
    QUICK_COMPLETE_CONFIRM = PixelDef("", Position.C, AspectRatio.U, "HollowZero.QUICK_COMPLETE_CONFIRM", {
        Resolution.FHD: [1501, 770, Offset.NONE],
        Resolution.QHD: [2017, 1027, Offset.NONE],
    })
    QUICK_COMPLETE_TIMEOUT = 15000
    GIVE_UP = PixelDef("0xCB0000", Position.R, AspectRatio.U, "HollowZero.GIVE_UP", {
        Resolution.FHD: [2224, 1018, Offset.NONE],
        Resolution.QHD: [2992, 1360, Offset.NONE]
    })
    COMPLETE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "HollowZero.COMPLETE", {
        Resolution.FHD: [2269, 1021, 2275, 1040, Offset.NONE],
        Resolution.QHD: [3145, 1370, Offset.NONE]
    })
    COMPLETE_DE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "HollowZero.COMPLETE_DE", {
        Resolution.FHD: [2284, 1028, 2290, 1034, Offset.NONE],
        Resolution.QHD: [3072, 1371, 3080, 1379, Offset.NONE]
    })

    # Dark TVs left of the first board: a click there is not a move
    SKIP_INTRO = PixelDef("", Position.C, AspectRatio.U, "HollowZero.SKIP_INTRO", {
        Resolution.FHD: [516, 825, Offset.NONE],
        Resolution.QHD: [688, 1100, Offset.NONE],
    })
    # Pressure gauge of the bottom bar, empty when a run starts. It shows over the Resonium cards, which come before the board
    RUN_HUD = AllOf(
        PixelDef("0x00B9FE", Position.C, AspectRatio.U, "HollowZero.RUN_HUD_MIDDLE", {
            Resolution.FHD: [1388, 975, Offset.NONE],
            Resolution.QHD: [1850, 1300, Offset.NONE],
        }),
        PixelDef("0x00A2FF", Position.C, AspectRatio.U, "HollowZero.RUN_HUD_RIGHT", {
            Resolution.FHD: [1462, 975, Offset.NONE],
            Resolution.QHD: [1950, 1300, Offset.NONE],
        }),
    )
    RUN_HUD_VARIATION = 10
    # The unskipped intro lasts about 23 s
    INTRO_TIMEOUT = 30000

    # TODO: Consider moving
    NEXT = PixelDef("", Position.R, AspectRatio.U, "HollowZero.NEXT", {
        Resolution.FHD: [2367, 1028, Offset.NONE],
        Resolution.QHD: [3181, 1371, Offset.NONE],
    })

    # Zone 1 on 2500 picked on the map; the stage list shows whether it is cleared
    @classmethod
    def OpenStage2500(cls):
        ClickWhile(cls.ZONE_1, cls.STAGE_MAP, variation=5, retryMs=500)
        ClickUntil(cls.POINTS_2500, cls.POINTS_2500_SELECTED, 300, cls.SELECTED_VARIATION)

    # Any stage can be quick completed with a Service Card: an uncleared 2500 is cleared that way.
    # None when 2500 is cleared, else why it could not be.
    @classmethod
    def EnsureStage2500Cleared(cls):
        Logger.Log(" +=+=+ EnsureStage2500Cleared +=+=+ ", LogLevel.DEBUG)
        if cls.POINTS_2500_CLEARED.Wait(300, cls.CLEARED_VARIATION):
            return None
        # a cleared stage greys Quick Complete out
        if not cls.QUICK_COMPLETE.Wait(1000, 10):
            return None
        Logger.Log("Withered Domain - Zone 1 on 2500 is not cleared, quick completing it.", LogLevel.INFO)
        if DryRun.Skip("quick complete Zone 1 on 2500", cls.QUICK_COMPLETE):
            return None
        Click(cls.QUICK_COMPLETE, 300)
        if not cls.QUICK_COMPLETE_POPUP.Wait(3000, 15):
            return Report.HOLLOW_ZERO_NOT_CLEARED
        Click(cls.QUICK_COMPLETE_CONFIRM, 300)
        return None if cls.WaitForStage2500Cleared() else Report.HOLLOW_ZERO_NOT_CLEARED

    # Closes whatever the quick completion shows; Esc that lands on the map picks the stage again
    @classmethod
    def WaitForStage2500Cleared(cls):
        deadline = TickCount() + cls.QUICK_COMPLETE_TIMEOUT
        while TickCount() < deadline:
            Sleep(1000)
            if cls.POINTS_2500_CLEARED.Wait(300, cls.CLEARED_VARIATION, False):
                Logger.Log("Zone 1 on 2500 quick completed.", LogLevel.INFO)
                return True
            if cls.STAGE_MAP.Wait(300, 5, False):
                cls.OpenStage2500()
                continue
            SendKey("Esc")
        Logger.Log("Zone 1 on 2500 did not show as cleared after the quick completion.", LogLevel.ERROR)
        return False

    # From anywhere to the Withered Domain stage selection.
    @classmethod
    def NavigateToHZ(cls):
        Logger.Log("NavigateToHZ Start", LogLevel.DEBUG)

        # 1. Comp Navigation to Lost Void (Hollow Zero)
        Logger.Log("Navigating within Compendium to Hollow Zero", LogLevel.VERBOSE)
        loadDelay = 250
        if IsInScreen(Game.PHONE_CIRCLE, 500):
            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 100, 10)
            loadDelay = 10000
        if IsInScreen(Compendium.CLOSE_BUTTON, 250, 10):
            Compendium.ClickOnCombatTab()
            Compendium.ClickOnCompendiumOption(CombatOptions.PERIODIC_CONQUEST)
            Compendium.ClickOnCombatStageType(WeeklyMode.LostVoid)
            loadDelay = 10000

        # 2. First into Withered Domain
        Logger.Log("Opening Withered Domain", LogLevel.VERBOSE)
        if Back.WaitForBackNormalButton(loadDelay):
            ClickUntil(HollowZero.RIGHT_SIDE, HollowZero.WITHERED_DOMAIN, 300, timeout=10000)
        if not IsInScreen(cls.STAGE_MAP, 2000, 5):
            raise ScreenNavError("Couldn't reach the Hollow Zero stage selection")
        Logger.Log("NavigateToHZ End", LogLevel.DEBUG)

    # From the Withered Domain stage selection into the run. Quitting a run comes back here.
    # None once deployed, else why the stage could not be selected.
    @classmethod
    def SelectHZStage(cls):
        Logger.Log("SelectHZStage Start", LogLevel.DEBUG)

        # 3. Selecting the Stage
        cls.OpenStage2500()
        failure = cls.EnsureStage2500Cleared()
        if failure:
            Logger.Log(f"Unable to continue: {failure}", LogLevel.ERROR)
            return failure
        # Deploy takes the place of Next on the squad screen: clicked again only while the stage list is still up
        ClickWhile(cls.NEXT, cls.POINTS_2500_SELECTED, 2000, cls.SELECTED_VARIATION, retryMs=1000)

        failure = HollowZeroSquad.Check()
        if failure:
            failure = HollowZeroAgentWait.Run(failure, cls.IsRunShown)
        if failure == HollowZeroAgentWait.IN_RUN:
            DryRun.End("go on with a Withered Domain run")
            return None
        if failure:
            level = LogLevel.INFO if (failure == Report.HOLLOW_ZERO_LEFT) else LogLevel.ERROR
            Logger.Log(f"Unable to deploy: {failure}", level)
            return failure
        Logger.Log("Deploying team.", LogLevel.VERBOSE)
        DryRun.End("deploy into a Withered Domain run", cls.NEXT)
        # Clicks on Deploy
        ClickWhile(cls.NEXT, HollowZeroSquad.SCREEN, variation=HollowZeroSquad.SCREEN_VARIATION, retryMs=1000)
        Confirm.AcceptOptions2(1000)
        cls.SkipIntro()

        Logger.Log("SelectHZStage End", LogLevel.DEBUG)
        return None

    @classmethod
    def IsRunShown(cls):
        return cls.RUN_HUD.Wait(50, cls.RUN_HUD_VARIATION, False)

    # Clicks through the intro of a run, up to its first cards or popup. MazeNavigation copes with whatever is left.
    @classmethod
    def SkipIntro(cls):
        start = TickCount()
        loaded = ClickUntil(cls.SKIP_INTRO, AnyOf(cls.RUN_HUD, Confirm.OPTION_1), 300, cls.RUN_HUD_VARIATION,
                            cls.INTRO_TIMEOUT, raiseOnTimeout=False)
        Logger.Log(f"Intro: {'run loaded' if loaded else 'run not loaded'} after {TickCount() - start} ms", LogLevel.DEBUG)

    # `runs` 0 keeps going until something fails.
    @classmethod
    def Run(cls, runs=0, withEndScreen=True):
        Logger.Log("+=+=+ HollowZero.Run +=+=+", LogLevel.DEBUG)
        done = 0
        stayPut = False
        try:
            if Lock.IsLocked(Lock.HOLLOW_ZERO):
                stayPut = True
                Logger.Log("Hollow Zero rewards are already capped this week, nothing to farm.", LogLevel.INFO)
                GlobalReport.AddItem("locked", Report.HOLLOW_ZERO, Report.HOLLOW_ZERO_CAPPED)
                return False
            MazeVisionWalk.Prepare()
            StatusOverlay.Step(Locale.Get("step.going_to_hollow_zero"))
            cls.NavigateToHZ()
            while (not runs) or (done < runs):
                MazeNavigation.stepPrefix = Locale.Get("step.hollow_zero_run").replace("{n}", str(done + 1)) + ": "
                # a killed game reopens asking to resume the run: only from the stage selection is it safe
                with Uninterruptible(f"Hollow Zero run {done + 1}"):
                    StatusOverlay.Step(MazeNavigation.stepPrefix + Locale.Get("step.selecting_stage"))
                    failure = cls.SelectHZStage()
                    if failure:
                        # a run the player started is theirs to finish
                        stayPut = failure == Report.HOLLOW_ZERO_DEPLOYED_BY_HAND
                        status = "nothing" if (failure == Report.HOLLOW_ZERO_LEFT) else "failed"
                        GlobalReport.AddItem(status, Report.HOLLOW_ZERO, Report.Runs(done) + ", " + failure)
                        return False
                    StatusOverlay.Step(MazeNavigation.stepPrefix + Locale.Get("step.in_maze"))
                    if not MazeNavigation.Run(False, cls.REWARDS_PER_RUN):
                        GlobalReport.AddItem("failed", Report.HOLLOW_ZERO, Report.Runs(done) + ", " + Report.HollowZeroRunFailed(done + 1))
                        return False
                    StatusOverlay.Step(MazeNavigation.stepPrefix + Locale.Get("step.leaving"))
                    if not cls.QuitRun():
                        GlobalReport.AddItem("failed", Report.HOLLOW_ZERO, Report.Runs(done) + ", " + Report.HollowZeroLeavingFailed(done + 1))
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
            cls.Finish(stayPut, withEndScreen)

    @classmethod
    def Finish(cls, stayPut, withEndScreen):
        MazeVisionWalk.Release()
        if not stayPut:
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
        if withEndScreen:
            Game.EndScreen()
            GlobalReport.EndReport()

    @classmethod
    def QuitRun(cls):
        Logger.Log("+=+=+ HollowZero.QuitRun +=+=+", LogLevel.DEBUG)
        SendKeyUntil("Esc", cls.GIVE_UP)
        ClickUntil(cls.GIVE_UP, Confirm.OPTIONS_2, 500, timeout=10000, raiseOnTimeout=False)
        Confirm.AcceptOptions2(1000)
        start = TickCount()
        deadline = start + cls.QUIT_TIMEOUT
        completeClicks = 0
        complete = GameLabel(cls.COMPLETE, cls.COMPLETE_DE)
        while TickCount() < deadline:
            if cls.STAGE_MAP.Wait(300, 5, False):
                Logger.Log(f"Stage selection back after {TickCount() - start} ms and {completeClicks} Complete clicks", LogLevel.DEBUG)
                return True
            if complete.Wait(300, 0, False):
                completeClicks += 1
                Logger.Log(f"Complete click {completeClicks} at {TickCount() - start} ms", LogLevel.DEBUG)
                complete.Click(50, 0, 100)
        Logger.Log("The stage selection did not come back after leaving the run.", LogLevel.ERROR)
        return False
