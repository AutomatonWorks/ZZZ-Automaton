import traceback

from automaton_commons.gui.OverlayNotice import OverlayNotice
from automaton_commons.gui.StageSelectCore import PresetStageIDs
from automaton_commons.screen.ScreenNav import BackToScreen, ScreenNavError
from automaton_commons.utils import FileHelper as FileHelperModule
from automaton_commons.utils.FileHelper import FileHelper
from automaton_commons.utils.IniValidator import IniValidator
from automaton_commons.utils.LaunchDisplay import LaunchDisplay
from automaton_commons.utils.LauncherCore import LauncherCore
from automaton_commons.utils.Logger import Logger, LogLevel
from automaton_commons.utils.Reminder import Reminder
from automaton_commons.utils.SettingsCache import SettingsCache
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.suites.MacroSuites import MacroSuites
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.Report import GlobalReport, Report

# =======================================
# Launcher core functions
# =======================================

class LauncherSuites(LauncherCore):

    @classmethod
    def InGameScreen(cls):
        return Game.PHONE_CIRCLE

    # Extra command line args for the vanilla exe, based on the conf.
    @classmethod
    def LaunchArgs(cls) -> str:
        args = LaunchDisplay.Args()
        confFile = FileHelper.GetConfFileLocation()
        if IniValidator.ValidateBool(SettingsCache.Read(confFile, FileHelperModule.Ini.Config.Section.GENERAL, "dx12_support", 0)):
            args = ("-use-d3d12 " + args).strip()
        return args

    # Many macros close their own run (end screen, report, end action): close only what they did not,
    # or the end screen key is pressed twice and toggles the menu shut again
    @classmethod
    def BeginRemoteRun(cls) -> None:
        GlobalReport.Clear()
        GlobalReport.ended = False
        Game.screenEnded = False

    @classmethod
    def FinishRemoteRun(cls, id_: str) -> None:
        if not Game.screenEnded:
            Game.EndScreen()
        if not GlobalReport.ended:
            GlobalReport.AddItem("done", Report.REMOTE_MACRO, id_)
            GlobalReport.EndReport()

    @classmethod
    def AbortRemoteRun(cls) -> None:
        if Game.screenEnded:
            FileHelper.WriteEndStatus("error")
        else:
            super().AbortRemoteRun()

    # Enters the game, then DoDailies with its report.
    @classmethod
    def PlayGameDailies(cls) -> None:
        gameState = State.GetInstance()  # noqa: F841  (kept from the AHK version)
        Logger.Log("-------------------Launching PlayGameDailies (via EnterGame)----------------", LogLevel.DEBUG)

        # Entering the game
        try:
            if not cls.EnterGame():
                return
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
            return

        # DoDailies
        try:
            GlobalReport.Clear()
            MacroSuites.DoDailies()
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
        finally:
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 400)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen()
            GlobalReport.AddItem("info", Report.MACRO, Report.DAILIES_ONLY + Report.ENTER_GAME)
            GlobalReport.EndReport()
        Logger.Log("----------------------Finished PlayGameDailies (via EnterGame)------------------", LogLevel.DEBUG)

    # Checks the saved stage, enters the game, then DoDailiesEnergyPreset with its report.
    @classmethod
    def PlayGameDailiesEnergyPreset(cls, withEndScreen: bool = True):
        Logger.Log("-------------------Launching PlayGameDailiesEnergyPreset (via EnterGame)----------------", LogLevel.DEBUG)

        gameState = State.GetInstance()
        stageDB = StageDatabase.GetInstance()

        # Validate preselection
        ids = PresetStageIDs()
        sTypeID = ids[0]
        stageID = ids[1]

        if (sTypeID == 0) or (stageID == 0):
            cls._AbortPreset("No stage is set for preset mode.")
            return False
        gameState.SetStageTypeID(sTypeID)
        gameState.SetStageID(stageID)

        # Enter the game
        OverlayNotice.Show("[PresetMode] Selected Stage: " + OverlayNotice.ARROW + " "
                           + stageDB.GetNameByID(sTypeID, stageID) + "\n\n" + Reminder.CheckReminders())
        try:
            if not cls.EnterGame():
                return None
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
            return None

        MacroSuites.RunDailiesEnergyPreset(withEndScreen, Report.DAILIES_ENERGY_PRESET + Report.ENTER_GAME)
        Logger.Log("----------------------Finished PlayGameDailiesEnergyPreset (via EnterGame)------------------", LogLevel.DEBUG)
        return True

    @classmethod
    def PlayGameOutpost(cls) -> None:
        Logger.Log("-------------------Launching the Outpost suite! (via EnterGame)-------------", LogLevel.DEBUG)
        # First get into the game
        try:
            if not cls.EnterGame():
                return
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
            return
        # Last Outpost
        MacroSuites.OutpostMacro()
        # open ended ~ either stops via reloading OR SuspendPc

    @classmethod
    def PlayGameHollowZero(cls) -> None:
        Logger.Log("-------------------Launching the Hollow Zero suite! (via EnterGame)-------------", LogLevel.DEBUG)
        try:
            if not cls.EnterGame():
                return
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
            return
        HollowZero.Run()

    # PlayGameDailiesEnergyPreset, then Hollow Zero and the outposts.
    @classmethod
    def PlayGameEverything(cls) -> None:
        Logger.Log("-------------------Launching PlayGameEverything (via EnterGame)-----", LogLevel.DEBUG)
        # First the dailies and battery on the saved stage
        if not cls.PlayGameDailiesEnergyPreset(False):
            return
        try:
            BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
            # Hollow Zero until this week's rewards are all claimed, a failure there does not stop the outposts
            HollowZero.Run(0, False)
            BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
            # Last Outpost
            MacroSuites.OutpostMacro()
            # open ended ~ either stops via reloading OR SuspendPc
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 400)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen("error")
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
