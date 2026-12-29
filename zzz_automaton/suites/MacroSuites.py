import atexit
import traceback

from automaton_commons.gui.menus.StageSelectCore import PresetStageIDs, RunStageSelect
from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.screen.navigation.ScreenNav import (
    BackToScreen,
    IsInScreen,
    OpenByKey,
    ScreenNavError,
)
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from yorha import Sleep, TickCount
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt
from zzz_automaton.battle.modes.VRTraining import VRTraining
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.Constants import (
    BatteryDefaults,
    Coffee,
    asciiArtAutoCombat,
    asciiArtPreset,
)
from zzz_automaton.dailies.BattlePass import BattlePass
from zzz_automaton.dailies.Dailies import Dailies
from zzz_automaton.dailies.Mail import Mail
from zzz_automaton.dailies.RiduWeekly import RiduWeekly
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.suites.EverythingSteps import EverythingSteps
from zzz_automaton.suites.OutpostSuite import OutpostSuite
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Bag import Bag
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.compendium_tabs.TrainingTarget import TrainingTarget
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.ui_navigation.OutpostRewards import OutpostRewards
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck
from zzz_automaton.utils.battery.RefillPlan import RefillBudget
from zzz_automaton.utils.config.GameIni import GameIni
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

# =======================================
# Macro functions - For in-game usage
# =======================================

class MacroSuites:

    # This function decides whether to skip dialogue or enter battle based on the current context.
    @staticmethod
    def HandleCurrentContext() -> None:
        Logger.Log("--------------------------------SkipOrBattle--------------------------------", LogLevel.DEBUG)

        if Battle.IsInBattle(25):
            Battle.DoBattle(BattleMaster.PRESET)
            return
        elif Back.NORMAL.Wait(25) and VRTraining.SWITCH_CHARACTER.Wait(25):
            VRTraining.ResetTeamRessources()
            return
        Game.SkipDialogue()

    # This function decides what to do, depending on which screen it is in
    @classmethod
    def HandleCurrentContextDeluxe(cls) -> None:
        Logger.Log("----------------------SkipOrBattleOrBpOrEmailOrCleanInv---------------------", LogLevel.DEBUG)

        if IsInScreen(Game.PHONE_CIRCLE, 25):
            MacroSuites.DoDailies()
        elif IsInScreen(Bag.BARDIC_NEEDLE, 25):
            Bag.CleanInventory()
        else:
            cls.HandleCurrentContext()

    @staticmethod
    def EnterVrTraining() -> None:
        from automaton_commons.LibCommon import ClickUntil
        from zzz_automaton.stage_select.StageSelect import (
            StageSelect,  # lazy: its class body reads the screen ratio
        )

        Logger.Log("--> EnterVrTraining Start", LogLevel.DEBUG)

        # Comp Navigation
        OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 600, 10)
        Compendium.ClickOnTacticsTab()
        ClickUntil(Compendium.FREE_TRAINING, StageSelect.Preset.Config(), 2000, 0, 10000)

        # Preset Selection
        preset = BattleMaster.LoadPreset(BattleMaster.PRESET)
        StageSelect.SelectTeam(preset, False)
        StageSelect.DeployTeam(costsBattery=False)
        Sleep(3000)

        # Battle Settings
        StatusOverlay.Step(Locale.Get("step.vr_training"))
        VRTraining.PrepareSettings()

        Logger.Log("<-- EnterVrTraining End", LogLevel.DEBUG)

    # Errands, mail, Battle Pass and outpost rewards, then back to the phone screen.
    @staticmethod
    def DoDailies() -> None:
        Logger.Log("--------------------------Launching DoDailies--------------------------", LogLevel.DEBUG)

        try:
            StatusOverlay.Step(Locale.Get("step.errands"))
            Dailies.DoDailies()
            StatusOverlay.Step(Locale.Get("step.mail"))
            Mail.ClaimAllMail()
            StatusOverlay.Step(Locale.Get("step.battle_pass"))
            BattlePass.Claim()
            OutpostRewards.Claim()
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
        finally:
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)

        Logger.Log("----------------------------Finished DoDailies!----------------------------", LogLevel.DEBUG)

    # False when neither the stage nor the account has a team: the run goes on without the fight
    @staticmethod
    def _HasTeamFor(typeID: int, stageID: int) -> bool:
        if BattleMaster.HasTeam(StageTeams.TeamFor(typeID, stageID)):
            return True
        Logger.Log("No team for the selected stage, skipping the combat.", LogLevel.INFO)
        GlobalReport.AddItem("nothing", Report.COMBAT, Report.NO_TEAM)
        return False

    @staticmethod
    def _ClaimAfterCombat() -> None:
        StatusOverlay.Step(Locale.Get("step.ridu_weekly"))
        RiduWeekly._DoRidu()
        StatusOverlay.Step(Locale.Get("step.battle_pass"))
        BattlePass.Claim()
        OutpostRewards.Claim()

    # Saved stage, no battery read: errands and mail, farms until the battery runs out
    # (OrchestratorUntilExhausted, Combat Sim and Area Patrol only, PresetModeCoffee), then
    # Ridu, Battle Pass and outpost rewards. No Training Target or Notorious Hunt rewards, on purpose.
    @staticmethod
    def DoDailiesEnergyPreset(withEndScreen: bool = True, macroDetail: str = "") -> bool:
        from zzz_automaton.stage_select.StageSelect import (
            StageSelect,  # lazy: its class body reads the screen ratio
        )

        Logger.Log("--------------------------Launching DoDailiesEnergyPreset--------------------------", LogLevel.DEBUG)
        Logger.PrintAscii(asciiArtPreset)

        # preset settings live in the active account (Accounts.ini), written by
        # the stage picker the preset launch modes open
        gameState = State.GetInstance()

        ids = PresetStageIDs()
        sTypeID = ids[0]
        stageID = ids[1]

        if (sTypeID == 0) or (stageID == 0):
            Logger.Log("Preset stage not configured, aborting.", LogLevel.ERROR)
            GlobalReport.AlertOrError(Locale.Get("preset.not_configured"))
            return False

        # Selected Combat; the battery is never read here, so nothing is restored
        gameState.SetRefillBudget(RefillBudget())
        gameState.SetStageTypeID(sTypeID)
        gameState.SetStageID(stageID)

        # Always start on an empty Report
        GlobalReport.Clear()
        GlobalReport.ChangeStart(Report.SelectedCombat(1))
        GlobalReport.SetHeader(Report.CombatHeader(1))

        # Snapshot before overwriting
        coffeePre = GameIni.ValidateCoffee(AccountSettings.Read("coffee", Coffee.SPECIAL))
        presetCoffee = GameIni.ValidateCoffee(AccountSettings.Read("PresetModeCoffee", Coffee.SPECIAL))

        def RestoreSettings(*_) -> None:
            AccountSettings.Write(coffeePre, "coffee")

        # Reload, Exit and the game closing end the app without running the finally below
        atexit.register(RestoreSettings)

        AccountSettings.Write(presetCoffee, "coffee")

        try:
            # Pre Combat
            StatusOverlay.Step(Locale.Get("step.errands"))
            Dailies.DoDailies()
            StatusOverlay.Step(Locale.Get("step.mail"))
            Mail.ClaimAllMail()

            # Combat (CombatSim or Area Patrol)
            if MacroSuites._HasTeamFor(sTypeID, stageID):
                StatusOverlay.Step(Locale.Get("step.combat"))
                OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
                Compendium.ClickOnTrainingTab()
                StageSelect.OrchestratorUntilExhausted()
                BackToScreen(Game.PHONE_CIRCLE, 20, 1400, 0)

            # Post Combat
            MacroSuites._ClaimAfterCombat()
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            GlobalReport.AddError(e)
        finally:
            # Restoring Config
            atexit.unregister(RestoreSettings)
            RestoreSettings()
            # Open end
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            GlobalReport.AddItem("info", Report.MACRO, macroDetail or Report.DAILIES_ENERGY_PRESET)
            if withEndScreen:
                Game.EndScreen()
                GlobalReport.EndReport()

        Logger.Log("----------------------------Finished DoDailiesEnergyPreset!----------------------------", LogLevel.DEBUG)
        return True

    # ==========================
    # Macros that utilize a GUI
    # ==========================

    # Reads the battery and opens the stage picker; after the combat, Training Target and
    # Notorious Hunt rewards. No dailies.
    @staticmethod
    def FarmMats() -> None:
        from zzz_automaton.stage_select.StageSelect import (
            StageSelect,  # lazy: its class body reads the screen ratio
        )

        gameState = State.GetInstance()

        Logger.Log("---------------------------Launching FarmMats----------------------------", LogLevel.DEBUG)
        gameState.SetInteractiveAuto(False)

        startTime = TickCount()
        try:
            Logger.PrintAscii(asciiArtAutoCombat)
            StatusOverlay.Step(Locale.Get("step.reading_battery"))
            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
            readBatt, ownedBbc, ownedEb = BatteryCheck.ReadBatteryBar(None)
            gameState.SetDetectedBattery(None if (readBatt is None) else int(readBatt))
            gameState.SetOwnedStock(ownedBbc, ownedEb)
            gameState.SetBattery(BatteryDefaults.AMOUNT if (readBatt is None) else readBatt)

            # Block until the user confirms the stage picker or closes it.
            StatusOverlay.Step(Locale.Get("step.picking_stage"))
            confirmed = RunStageSelect()
            Logger.Log(f"- Time taken to pick stage: {TickCount() - startTime}ms", LogLevel.VERBOSE)
            if confirmed:
                # Combat
                StatusOverlay.Step(Locale.Get("step.combat"))
                TrainingTarget.Toggle(False)
                StageSelect.Orchestrator()
                BackToScreen(Game.PHONE_CIRCLE, 20, 1400, 0)

                # Post Combat - TrainingTarget
                StatusOverlay.Step(Locale.Get("step.training_target"))
                TrainingTarget.Toggle(True)
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

                # Post Combat - NotoHunt rewards
                StatusOverlay.Step(Locale.Get("step.notorious_hunt_rewards"))
                NotoriousHunt.ClaimNotoriousHuntRewards()
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

                Game.EndScreen()
            BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

            Logger.Log("-------------------------Finished FarmMats!--------------------------", LogLevel.DEBUG)
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen("error")
            GlobalReport.AddError(e)

    # Reads the battery, the picker plans the runs (Orchestrator), every stage type: errands and
    # mail, combat, then Training Target, Notorious Hunt rewards, Ridu, Battle Pass and outpost rewards.
    @staticmethod
    def DoDailiesEnergy(withEndScreen: bool = True):
        from zzz_automaton.stage_select.StageSelect import (
            StageSelect,  # lazy: its class body reads the screen ratio
        )

        gameState = State.GetInstance()

        Logger.Log("--------------------------Launching DoDailiesEnergy--------------------------", LogLevel.DEBUG)
        gameState.SetInteractiveAuto(True)

        startTime = TickCount()
        try:
            Logger.PrintAscii(asciiArtAutoCombat)

            OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
            readBatt, ownedBbc, ownedEb = BatteryCheck.ReadBatteryBar(None)
            gameState.SetDetectedBattery(None if (readBatt is None) else int(readBatt))
            gameState.SetOwnedStock(ownedBbc, ownedEb)
            gameState.SetBattery(BatteryDefaults.AMOUNT if (readBatt is None) else readBatt)

            # Block until the user confirms the stage picker or closes it.
            StatusOverlay.Step(Locale.Get("step.picking_stage"))
            confirmed = RunStageSelect()
            Logger.Log(f"- Time taken to pick stage: {TickCount() - startTime}ms", LogLevel.VERBOSE)
            BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            if confirmed:
                # Always start on an empty Report
                GlobalReport.Clear()
                GlobalReport.ChangeStart(Report.SelectedCombat())
                GlobalReport.SetHeader(Report.CombatHeader())
                # Pre Combat
                StatusOverlay.Step(Locale.Get("step.errands"))
                Dailies.DoDailies()
                StatusOverlay.Step(Locale.Get("step.mail"))
                Mail.ClaimAllMail()

                if MacroSuites._HasTeamFor(int(gameState.GetStageTypeID()), int(gameState.GetStageID())):
                    # Combat
                    StatusOverlay.Step(Locale.Get("step.combat"))
                    TrainingTarget.Toggle(False)
                    StageSelect.Orchestrator()
                    BackToScreen(Game.PHONE_CIRCLE, 20, 1400, 0)

                    # Post Combat - TrainingTarget
                    StatusOverlay.Step(Locale.Get("step.training_target"))
                    TrainingTarget.Toggle(True)
                    BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

                # Post Combat - NotoHunt rewards
                StatusOverlay.Step(Locale.Get("step.notorious_hunt_rewards"))
                NotoriousHunt.ClaimNotoriousHuntRewards()
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

                # Post Combat - Ridu
                MacroSuites._ClaimAfterCombat()

                if withEndScreen:
                    Game.EndScreen()

                    # Report
                    GlobalReport.AddItem("info", Report.MACRO, Report.DAILIES_ENERGY)
                    GlobalReport.EndReport()
            gameState.SetInteractiveAuto(False)
            Logger.Log("--------------------------Finished DoDailiesEnergy!--------------------------", LogLevel.DEBUG)
            return confirmed
        except Exception as e:
            gameState.SetInteractiveAuto(False)
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen("error")
            GlobalReport.AddError(e)
            GlobalReport.EndReport()
            return None

    # DoDailiesEnergy (or its saved-stage variant), then Hollow Zero and the outposts.
    @classmethod
    def DoEverything(cls, usePreset: bool = False) -> None:
        Logger.Log("--------------------------Launching DoEverything--------------------------", LogLevel.DEBUG)
        if usePreset:
            cls.DoDailiesEnergyPreset(False)
        elif not cls.DoDailiesEnergy(False):
            return
        try:
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
            if EverythingSteps.HasHollowZero():
                StatusOverlay.Step(Locale.Get("step.hollow_zero"))
                HollowZero.Run(0, False)
                BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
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
        Logger.Log("--------------------------Finished DoEverything!--------------------------", LogLevel.DEBUG)
