from automaton_commons.LibCommon import Click
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, OpenByKey
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


class RiduWeekly:
    EXCLAMATION = PixelDef("0xFF0100", Position.C, AspectRatio.U, "RiduWeekly.EXCLAMATION", {
        Resolution.FHD: [ 752,  845, Offset.NONE],
        Resolution.QHD: [1011, 1133, Offset.NONE]
    })
    SCREEN = PixelDef("0xFF9500", Position.C, AspectRatio.U, "RiduWeekly.SCREEN", {
        Resolution.FHD: [450, 160, 480, 200, Offset.NONE],
        Resolution.QHD: [605, 213, 645, 267, Offset.NONE]
    })
    GREEN_TILE = PixelDef("0xCFFF2D", Position.C, AspectRatio.U, "RiduWeekly.GREEN_TILE", {
        Resolution.FHD: [600, 400, 1200,  900, Offset.NONE],
        Resolution.QHD: [806, 533, 1612, 1200, Offset.NONE]
    })
    REWARDS = PixelDef("",         Position.C, AspectRatio.U, "RiduWeekly.REWARDS", {
        Resolution.FHD: [1825, 550, Offset.NONE],
        Resolution.QHD: [2452, 733, Offset.NONE]
    })

    @classmethod
    def ClaimRiduWeekly(cls):
        Logger.Log("----> ClaimRiduWeekly Start", LogLevel.DEBUG)

        if cls.EXCLAMATION.Wait(449):
            Click(cls.EXCLAMATION, 700)
            screenOpened = cls.SCREEN.Wait(5010)
            if screenOpened:
                Sleep(200)
                if not DryRun.Skip("claim the Ridu weekly tiles and rewards", cls.REWARDS):
                    cls._RiduWeeklyGrid()
                    # RiduWeeklyRewards:
                    Click(cls.REWARDS)
            Sleep(300)
            BackToScreen(Compendium.CLOSE_BUTTON, 10, 500, 0, "", "", 10)
            if not screenOpened:
                # not locked: a later run tries again
                Logger.Log("The Ridu weekly screen did not open", LogLevel.ERROR)
                GlobalReport.AddItem("failed", Report.RIDU, Report.RIDU_NOT_OPENED)
                return
            GlobalReport.AddItem("done", Report.RIDU)
        else:
            GlobalReport.AddItem("nothing", Report.RIDU, Report.NOTHING_TO_CLAIM)
        Lock.UpdateLock(Lock.RIDU_WEEKLY)
        Logger.Log("<---- ClaimRiduWeekly End", LogLevel.DEBUG)

    # Clicks on all the GREEN tiles
    @classmethod
    def _RiduWeeklyGrid(cls):
        for index in range(1, 10):
            ret = cls.GREEN_TILE.Wait(1000, 25)
            if ret:
                Logger.Log(f"Found tile {index} and clicking on it!", LogLevel.DEBUG)
                Click(ret)
                Sleep(800)
            else:
                # Exit early from the loop
                Logger.Log("Tile not found, exiting.", LogLevel.DEBUG)
                return False

    @classmethod
    def _DoRidu(cls):
        Logger.Log("----> DoRidu Start", LogLevel.DEBUG)
        if Game.CompendiumEXChecker():
            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
            cls.ClaimRiduWeekly()
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
        Logger.Log("<---- DoRidu End", LogLevel.DEBUG)
