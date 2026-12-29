import traceback

from automaton_commons.gui.menus.StageSelectCore import PresetStageIDs
from automaton_commons.i18n.Locale import Locale
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, ScreenNavError
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.config.SettingsCache import SettingsCache
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.launch.LaunchDisplay import LaunchDisplay
from automaton_commons.utils.launch.LauncherCore import LauncherCore
from automaton_commons.utils.storage import FileHelper as FileHelperModule
from automaton_commons.utils.storage.FileHelper import FileHelper
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.suites.EverythingSteps import EverythingSteps
from zzz_automaton.suites.MacroSuites import MacroSuites
from zzz_automaton.suites.OutpostSuite import OutpostSuite
from zzz_automaton.suites.PresetNotice import PresetNotice
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

# =======================================
# Launcher core functions
# =======================================

class LauncherSuites(LauncherCore):
    LAUNCH_QUIET_MS = 15000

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

    # Enters the game, then DoDailies with its report.
    @classmethod
    def PlayGameDailies(cls) -> None:
        gameState = State.GetInstance()  # noqa: F841  (kept from the AHK version)
        Logger.Log("-------------------Launching PlayGameDailies (via EnterGame)----------------", LogLevel.DEBUG)

        # Entering the game
        if not cls.EnterGameOrEnd():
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
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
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

        # Validate preselection
        ids = PresetStageIDs()
        sTypeID = ids[0]
        stageID = ids[1]

        if (sTypeID == 0) or (stageID == 0):
            cls._AbortPreset(Locale.Get("launch.preset.no_stage"))
            return False
        gameState.SetStageTypeID(sTypeID)
        gameState.SetStageID(stageID)

        # Enter the game
        if not LauncherCore.accountVerified:
            PresetNotice.Show(sTypeID, stageID, everything=(not withEndScreen))
        if not cls.EnterGameOrEnd():
            return None

        MacroSuites.DoDailiesEnergyPreset(withEndScreen, Report.DAILIES_ENERGY_PRESET + Report.ENTER_GAME)
        Logger.Log("----------------------Finished PlayGameDailiesEnergyPreset (via EnterGame)------------------", LogLevel.DEBUG)
        return True

    @classmethod
    def PlayGameOutpost(cls) -> None:
        Logger.Log("-------------------Launching the Outpost suite! (via EnterGame)-------------", LogLevel.DEBUG)
        # First get into the game
        if not cls.EnterGameOrEnd():
            return
        # Last Outpost
        OutpostSuite.Run()

    @classmethod
    def PlayGameHollowZero(cls) -> None:
        Logger.Log("-------------------Launching the Hollow Zero suite! (via EnterGame)-------------", LogLevel.DEBUG)
        if not cls.EnterGameOrEnd():
            return
        HollowZero.Run()

    # The card of the active account's preset run, for an all accounts run that shows it before the login.
    @staticmethod
    def ShowPresetCard() -> None:
        sTypeID, stageID = PresetStageIDs()
        PresetNotice.Show(sTypeID, stageID, everything=True)

    # PlayGameDailiesEnergyPreset, then Hollow Zero and the outposts.
    @classmethod
    def PlayGameEverything(cls) -> None:
        Logger.Log("-------------------Launching PlayGameEverything (via EnterGame)-----", LogLevel.DEBUG)
        # First the dailies and battery on the saved stage
        if not cls.PlayGameDailiesEnergyPreset(False):
            return
        try:
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
            # Hollow Zero until this week's rewards are all claimed, a failure there does not stop the outposts
            if EverythingSteps.HasHollowZero():
                HollowZero.Run(0, False)
                BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
            # Last Outpost
            OutpostSuite.Run(EverythingSteps.HasOutposts())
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
