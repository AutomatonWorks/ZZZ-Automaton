"""ZZZ-Automaton entry point (ZZZ-Automaton.ahk2).

Threads: main() runs the Qt event loop on the main thread (GUI windows, overlay, tray). The AHK
script's auto-execute section (AppBootstrap.run, the hotkeys, LaunchFlow.decide) runs on a
"startup" thread, as it blocks on alerts, menus and game launches. Hotkeys come from the
Yorha hook thread, timers from the Yorha timer thread, macros run on the macro thread.
"""

from __future__ import annotations

import os
import sys
import threading

import yorha
import zzz_automaton
from automaton_commons import LibCommon
from automaton_commons.gui import ConfigPayloadCore, MacroMenuCore, StageSelectCore
from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.gui.StageSelectCore import PrepareStageSelect, PresetStageChosen
from automaton_commons.gui.StatusOverlay import StatusOverlay
from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import WaitForGameProcess
from automaton_commons.remote import RemoteCli, RemoteSchema
from automaton_commons.types import StageDatabaseCore
from automaton_commons.utils import (
    AppBootstrap as AppBootstrapModule,
)
from automaton_commons.utils import (
    AppVersion,
    BasicAutoCore,
    CalendarUpdate,
    ImageLoader,
    IniUpdater,
    LauncherCore,
    MacroStack,
    Reminder,
    ReportCore,
)
from automaton_commons.utils import (
    DevMode as DevModeModule,
)
from automaton_commons.utils import (
    FileHelper as FileHelperModule,
)
from automaton_commons.utils import (
    IniValidator as IniValidatorModule,
)
from automaton_commons.utils import (
    LaunchFlow as LaunchFlowModule,
)
from automaton_commons.utils.AccountHotkeys import AccountHotkeys
from automaton_commons.utils.AppBootstrap import AppBootstrap
from automaton_commons.utils.DevMode import DevMode
from automaton_commons.utils.FileHelper import FileHelper
from automaton_commons.utils.IniValidator import IniValidator
from automaton_commons.utils.LaunchFlow import LaunchFlow
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import SetTimerOnOwnThread
from zzz_automaton import Constants
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.NewTeamPrompt import NewTeamPrompt
from zzz_automaton.battle.StageTeams import StageTeams
from zzz_automaton.gui.ConfigPayload import AccountForm, ConfigBlock
from zzz_automaton.gui.MacroMenu import MacroMenu
from zzz_automaton.gui.StageSelectLogic import StageSelectHooks
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.login.LoginManager import LoginManager
from zzz_automaton.suites.LauncherSuites import LauncherSuites
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.Bounty import Bounty
from zzz_automaton.utils.Key import Key
from zzz_automaton.utils.Lock import Lock
from zzz_automaton.utils.Report import GlobalReport
from zzz_automaton.utils.ResetRules import ResetRules

PACKAGE_DIR = os.path.dirname(os.path.abspath(zzz_automaton.__file__))


# =======================================
# Things the game provides (@host)
# =======================================
def AssignHosts() -> None:
    FileHelperModule.App = Constants.App
    FileHelperModule.Ini = Constants.Ini
    confFile = FileHelper.GetConfFileLocation()
    for module in (BasicAutoCore, DevModeModule, ReportCore, Reminder, LaunchFlowModule):
        module.CONF_FILE = confFile
    CalendarUpdate.CALENDAR_URL = Constants.App.calendarUrl
    Reminder.BOUNTY_IDS = list(Bounty.RULES)
    LocaleModule.Lang_en = Lang_en
    MacroStack.GlobalReport = GlobalReport
    LibCommon.ResetRules = ResetRules
    IniValidatorModule.ResetRules = ResetRules
    IniValidatorModule.StageDatabase = StageDatabase
    IniValidatorModule.StageTypeDatabase = StageTypeDatabase
    StageDatabaseCore.StageTypeDatabase = StageTypeDatabase
    AppVersion.VERSION_FILE = os.path.join(PACKAGE_DIR, "VERSION")
    ImageLoader.IMAGE_DIR = os.path.join(PACKAGE_DIR, ".img")
    IniUpdater.SCHEMA_FILE = os.path.join(PACKAGE_DIR, "utils", "IniGenerator.py")
    AppBootstrapModule.LaunchOption = LaunchOption
    AppBootstrapModule.MacroMenu = MacroMenu
    AppBootstrapModule.Lock = Lock
    LaunchFlowModule.LauncherSuites = LauncherSuites
    LaunchFlowModule.LaunchOption = LaunchOption
    LaunchFlowModule.configBlock = ConfigBlock
    LauncherCore.Game = Game
    LauncherCore.MacroMenu = MacroMenu
    LauncherCore.LoginManager = LoginManager
    LauncherCore.GlobalReport = GlobalReport
    ConfigPayloadCore.LaunchOption = LaunchOption
    ConfigPayloadCore.StageDatabase = StageDatabase
    ConfigPayloadCore.StageTypeDatabase = StageTypeDatabase
    ConfigPayloadCore.Lock = Lock
    MacroMenuCore.configBlock = ConfigBlock
    StageSelectCore.State = State
    StageSelectCore.StageSelectHooks = StageSelectHooks
    StageSelectCore.StageDatabase = StageDatabase
    StageSelectCore.StageTypeDatabase = StageTypeDatabase
    StageSelectCore.configBlock = ConfigBlock
    RemoteSchema.AccountGroups = AccountForm
    RemoteSchema.StageTeams = StageTeams.PayloadJson


def _StripBurnoutFromOcrNames() -> None:
    from automaton_commons.screen.LibOCR import LibOCR
    LibOCR.NameStripTexts.append(StageDatabase.GetInstance().BURNOUT)


def RegisterGameTimers() -> None:
    from zzz_automaton.suites.ContextSuites import ContextSuite

    AppBootstrap.ApplyOnSave(RegisterScreenKeys)
    # AHK refreshed every 500 ms on its one timer thread. Key screens are told apart by pixels now, so hints follow
    # the screen faster, and on a thread of their own a slow tick (the first OCR loads the engine) never holds up
    # the other background timers.
    SetTimerOnOwnThread(ContextSuite.ConfigureAllBindings, 200, "screen-keys")


# The key sets read the QoL keys, so a settings save builds and registers them again.
def RegisterScreenKeys() -> None:
    from automaton_commons.screen.ScreenKeys import ScreenKeys
    from zzz_automaton.ui_navigation.keyhints.AgentListScreen import AgentListScreen
    from zzz_automaton.ui_navigation.keyhints.AgentScreen import AgentScreen
    from zzz_automaton.ui_navigation.keyhints.BagScreens import BagScreens
    from zzz_automaton.ui_navigation.keyhints.CompendiumScreen import CompendiumScreen
    from zzz_automaton.ui_navigation.keyhints.EquipGrids import EquipGrids

    # a new list, so a refresh running on the timer thread keeps iterating the old one
    ScreenKeys.sets = []
    ScreenKeys.Register(EquipGrids.All())
    ScreenKeys.Register(AgentScreen.All())
    ScreenKeys.Register(BagScreens.All())
    ScreenKeys.Register(CompendiumScreen.All())
    ScreenKeys.Register(AgentListScreen.All())


# =======================================
# Launch modes
# =======================================
def RunLaunchMode(launchMode, stageChosen) -> None:
    buttons = LaunchOption.BUTTONS
    if launchMode == LaunchOption.LAUNCH_GUI:
        Logger.Log("Launch Mode selected: Launch menu", LogLevel.INFO)
        LaunchFlow.ShowMenu()
    elif launchMode == LaunchOption.LAUNCH:
        Logger.Log("Launch Mode selected: Launch", LogLevel.INFO)
        # the game process may not exist yet (XXMI, slow start), so the exit timer stays off until it does
        AppBootstrap.PauseExitTimer()
        try:
            LauncherSuites.LaunchGame()
            WaitForGameProcess()
        finally:
            AppBootstrap.ResumeExitTimer()
    elif launchMode == LaunchOption.LAUNCH_LOGIN:
        Logger.Log("Launch Mode selected: Launch + Enter the game", LogLevel.INFO)
        StatusOverlay.RunMacro(buttons[LaunchOption.LAUNCH_LOGIN]["label"], lambda: LauncherSuites.EnterGame())
    elif launchMode == LaunchOption.BASIC_AUTO:
        Logger.Log("Launch Mode selected: Launch + Enter + BasicAutomaton", LogLevel.INFO)
        StatusOverlay.RunMacro(buttons[LaunchOption.BASIC_AUTO]["label"], lambda: LauncherSuites.PlayGameBasic())
    elif launchMode == LaunchOption.PRESET_AUTO:
        Logger.Log("Launch Mode selected: Launch + Enter + PresetAutomaton", LogLevel.INFO)
        if not PickPresetStage(stageChosen):
            # Cancelling the picker must not leave the user with no window
            # at all - fall back to the launch menu rather than a dead end.
            LaunchFlow.ShowMenu()
            return
        StatusOverlay.RunMacro(buttons[LaunchOption.PRESET_AUTO]["label"], lambda: LauncherSuites.PlayGamePreset())
    elif launchMode == LaunchOption.OUTPOST:
        Logger.Log("Launch Mode selected: Launch + Enter + Outposts", LogLevel.INFO)
        StatusOverlay.RunMacro(buttons[LaunchOption.OUTPOST]["label"], lambda: LauncherSuites.PlayGameOutpost())
    elif launchMode == LaunchOption.HOLLOW_ZERO:
        Logger.Log("Launch Mode selected: Launch + Enter + Hollow Zero", LogLevel.INFO)
        StatusOverlay.RunMacro(buttons[LaunchOption.HOLLOW_ZERO]["label"], lambda: LauncherSuites.PlayGameHollowZero())
    elif launchMode == LaunchOption.EVERYTHING:
        Logger.Log("Launch Mode selected: Launch + Enter + PresetAuto + Hollow Zero + Outposts", LogLevel.INFO)
        if not PickPresetStage(stageChosen):
            LaunchFlow.ShowMenu()
            return
        StatusOverlay.RunMacro(buttons[LaunchOption.EVERYTHING]["label"], lambda: LauncherSuites.PlayGameEverything())
    else:
        Logger.Log("No valid mode found, opening the launch menu.", LogLevel.INFO)
        LaunchFlow.ShowMenu()


# The picker can stay open longer than WAIT_CLOSE before the game exists
def PickPresetStage(alreadyChosen) -> bool:
    AppBootstrap.PauseExitTimer()
    try:
        chosen = PresetStageChosen(alreadyChosen)
    finally:
        AppBootstrap.ResumeExitTimer()
    return chosen


# Labels from the config block's team list, already built for this payload
def EnabledTeamList(config: dict) -> list[list]:
    labels = {team["id"]: team["label"] for team in config["stage_teams"]["teams"]}
    teams = []
    for teamID in BattleMaster.EnabledTeams():
        teams.append([teamID, labels[teamID]])
    return teams


def SelectReplyTeam(reply) -> None:
    team = GuiBridge.JsonNum(reply, "team")
    if team != "":
        BattleMaster.SelectTeam(team)


def _Run(label: str, fn):
    return lambda *_: StatusOverlay.RunMacro(label, fn)


# The macro menu blocks until the user picks, so it gets its own thread rather than the hotkey dispatcher's.
def _ShowMacroMenu(*_) -> None:
    threading.Thread(target=MacroMenu.Show, name="macro-menu", daemon=True).start()


# =======================================
# Main hotkeys
# =======================================
def HotkeyDefs() -> list[dict]:
    from zzz_automaton.dailies.BattlePass import BattlePass
    from zzz_automaton.dailies.Dailies import Dailies
    from zzz_automaton.dailies.Mail import Mail
    from zzz_automaton.suites.MacroSuites import MacroSuites
    from zzz_automaton.ui_navigation.Bag import Bag

    defs = [
        {"name": "DailiesHK", "default": "~Tab & 1", "opt": "P0 T1", "func": _Run("Do Errands", lambda: Dailies.DoDailies())},
        {"name": "BattlePassHK", "default": "~Tab & 2", "opt": "P0 T1", "func": _Run("Claim BP", lambda: BattlePass.Claim())},
        {"name": "MailHK", "default": "~Tab & 3", "opt": "P0 T1", "func": _Run("Claim Mail", lambda: Mail.ClaimAllMail())},
        {"name": "CleanInventoryHK", "default": "~Tab & 4", "opt": "P0 T1", "func": _Run("Clean Inventory", lambda: Bag.CleanInventory())},
        {"name": "OutpostHK", "default": "~Tab & 7", "opt": "P0 T1", "func": _Run("Do Outposts", lambda: MacroSuites.OutpostMacro())},

        {"name": "AutoCombatHK", "default": "~F5", "opt": "P0 T1", "func": _Run("Farm Mats", lambda: MacroSuites.AutoCombat())},
        {"name": "BasicAutomatonHK", "default": "~F7", "opt": "P0 T1", "func": _Run("Do dailies", lambda: MacroSuites.BasicAutomaton())},
        {"name": "InteractiveAutomatonHK", "default": "~F8", "opt": "P0 T1",
         "func": _Run("Do dailies and battery", lambda: MacroSuites.InteractiveAutomaton())},
        {"name": "PresetAutomatonHK", "default": "~Alt & F8", "opt": "P0 T1",
         "func": _Run("Preset automaton", lambda: MacroSuites.PresetAutomaton())},
        {"name": "HandleContextHK", "default": "unassigned", "opt": "P0 T2",
         "func": _Run("Handle context", lambda: MacroSuites.HandleCurrentContext())},

        {"name": "MacroMenuHK", "default": "Home", "opt": "P0 T2", "func": _ShowMacroMenu},

        {"name": "PauseHK", "default": "Pause", "opt": "P10 T1 S", "func": lambda *_: AppBootstrap.ToggleManualPause()},
        {"name": "ReloadHK", "default": "Insert", "opt": "P10 T1 Panic", "func": lambda *_: AppBootstrap.Reload()},
        {"name": "ExitHK", "default": "Delete", "opt": "P10 T1", "func": lambda *_: AppBootstrap.ExitApp()},

        {"name": "ExitGameHK", "default": "~Tab & 5", "opt": "P10 T1", "func": _Run("Exit game", lambda: LoginManager.ExitGame())},
        {"name": "RelogHK", "default": "~Tab & 6", "opt": "P10 T1", "func": _Run("Relog", lambda: LoginManager.Relog())},


        # Some secret functions and macros for those who look at the code!
        # To use these more `advanced` functions, go to the .conf file and edit the name of the
        # corresponding macro. (left side of the `=`)
        # Usually, adding DX (Deluxe) before the HK part of the name (HotKey) should suffice!
        # Example: HandleContextHK -> HandleContextDXHK
        {"name": "HandleContextDXHK", "default": "unassigned", "opt": "P0 T2",
         "func": _Run("Handle context deluxe", lambda: MacroSuites.HandleCurrentContextDeluxe())},
    ]
    defs.extend(AccountHotkeys.Build(LoginManager))
    return defs


# Registers the game's hotkeys from the conf. A settings save clears every hotkey and runs this again.
def RegisterHotkeys() -> None:
    from automaton_commons.screen.ScreenKeys import ScreenKeys
    from zzz_automaton.suites.ContextSuites import ContextSuite

    IniValidator.MakeHotkey(HotkeyDefs())
    # The AHK source build registered app.testing's TestFunction here; that test code is not part of the port.
    DevMode.RegisterHotkeys(lambda *_: "")
    # the context bindings and screen keys register their keys again on the next refresh
    ContextSuite.lastState.clear()
    with ScreenKeys._lock:
        ScreenKeys.active.clear()


# =======================================
# Script initialization (the AHK auto-execute section)
# =======================================
def Startup() -> None:
    CalendarUpdate.Start()
    try:
        AppBootstrap.Run({
            "modsId": "ZZMI",
            "savFile": True,
            "afterMods": _StripBurnoutFromOcrNames,
            "afterTimers": RegisterGameTimers,
        })
        AppBootstrap.perf.Lap("AppBootstrap.run end")
        LaunchFlow.Configure({
            "run": RunLaunchMode,
            "beforeMenu": lambda: NewTeamPrompt.AskIfNeeded(),
            "onMenuReply": SelectReplyTeam,
            "teams": EnabledTeamList,
            "currentTeam": BattleMaster.PRESET,
            # a clean install asks about every team in the setup wizard, so none of them is new
            "onSetupDone": lambda: NewTeamPrompt.MarkKnown(list(BattleMaster.TEAM_VALUES)),
        })

        AppBootstrap.perf.Lap("LaunchFlow.configure")
        AppBootstrap.ApplyOnSave(RegisterHotkeys)
        AppBootstrap.perf.Lap("hotkeys")
        AppBootstrap.InstallTray(lambda: MacroMenu.Show(), ConfigBlock)
        AppBootstrap.perf.Lap("tray")

        AppBootstrap.ApplyOnSave(Key.LoadKeyMap)
        AppBootstrap.perf.Lap("key map")

        # ==========================================
        # Launching after everything has been set up
        # ==========================================

        # IMPORTANT: decide must be called AFTER hotkey definitions to allow reloading !!!
        #            With more complex LaunchOptions the more needed it is to be allow reloading
        AppBootstrap.FinishStartup()
        PrepareStageSelect()
        LaunchFlow.Decide()
    except SystemExit:
        pass
    except Exception as error:
        # An AHK auto-execute error stops the section and shows AHK's error dialog; the hotkeys already set
        # up keep working. AHK always had a tray icon to exit from: without ours yet, exit after the dialog.
        Logger.LogException(error)
        GuiBridge.Alert(Locale.Get("app.unhandled_error.message").replace("{1}", f"{type(error).__name__}: {error}"),
                        Locale.Get("app.unhandled_error.title"))
        if AppBootstrap.tray is None:
            AppBootstrap.ExitApp(1)


def Main() -> int:
    from PySide6.QtCore import QTimer

    from automaton_gui.App import BuildApp, GuiHost

    AssignHosts()
    # the manager's agent changing settings while the app is closed: answer and exit, before anything else starts
    if RemoteCli.IsRun():
        return RemoteCli.Run()
    app = BuildApp()
    app.setQuitOnLastWindowClosed(False)
    # a reload's new copy got here while the old one exited; from here on the two would share things
    AppBootstrap.WaitForReplacedProcess()
    # one copy only: launching again focuses the game, like a start with the game already open
    if AppBootstrap.SingleInstance(Constants.App.name, lambda: LibCommon.ActivateGame()):
        return 0
    AppBootstrap.ExitOnCtrlC()
    host = GuiHost(app, GuiBridge.OnGuiMessage)
    GuiBridge.Start(host)
    yorha.Start()
    # once the event loop runs, so the startup's first alert already has a GUI to open in
    QTimer.singleShot(0, lambda: threading.Thread(target=Startup, name="startup", daemon=True).start())
    app.exec()
    yorha.Stop()
    return AppBootstrap.exitCode


if __name__ == "__main__":
    sys.exit(Main())
