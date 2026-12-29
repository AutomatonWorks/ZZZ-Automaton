from automaton_commons.remote.Uninterruptible import Uninterruptible
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.Constants import TrainingOptions
from zzz_automaton.screen.GameLabel import GameLabel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.stage_select.StageLoadout import StageLoadout
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.compendium_tabs.CompendiumStageSelect import CompendiumStageSelect
from zzz_automaton.utils.battery.BatteryCheck import BatteryCheck
from zzz_automaton.utils.calendar.Bounty import Bounty
from zzz_automaton.utils.reporting.Report import GlobalReport


class StageSelect(StageLoadout):

    MAINTENANCE_ACCEPT = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "StageSelect.MAINTENANCE_ACCEPT", {
        Resolution.FHD: [1324, 676, Offset.NONE],
        Resolution.QHD: [1779, 901, Offset.NONE]
    })
    BOTTOM_RIGHT_CONFIRM = PixelDef("",         Position.R, AspectRatio.U, "StageSelect.BOTTOM_RIGHT_CONFIRM", {
        Resolution.FHD: [2371, 1026, Offset.NONE],
        Resolution.QHD: [3186, 1368, Offset.NONE]
    })

    class CombatSim:
        STAGE_SCREEN = PixelDef("0xC2C2C2", Position.R, AspectRatio.U, "CombatSim.STAGE_SCREEN", {
            Resolution.FHD: [2096, 57, Offset.NONE], Resolution.WUXGA: [2096, 117, Offset.NONE],
            Resolution.QHD: [2821, 76, Offset.NONE], Resolution.WQXGA: [2821, 156, Offset.NONE]
        })  # v of Level

        SCROLL_LEFT = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "CombatSim.SCROLL_LEFT", {
            Resolution.FHD: [386,  772, 443, 1080, Offset.NONE],
            Resolution.QHD: [515, 1030, 590, 1440, Offset.NONE]
        })
        SCROLL_RIGHT = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "CombatSim.SCROLL_RIGHT", {
            Resolution.FHD: [2130,  772, 2220, 1080, Offset.NONE],
            Resolution.QHD: [2840, 1030, 2960, 1440, Offset.NONE]
        })
        # Whole card row, spanning all 5 possible visible cards, generous both ways. A per-card
        # box couldn't survive a boost "Double" tag shifting the name text - this is OCR'd as one
        # block and clicks land at the matched line's own measured position instead.
        CARD_LIST_AREA = PixelDef("",       Position.C, AspectRatio.U, "CombatSim.CARD_LIST_AREA", {
            Resolution.FHD: [430,  730, 2120, 785,  Offset.CARD_SCREEN_RATIO],
            Resolution.QHD: [580,  970, 2855, 1040, Offset.CARD_SCREEN_RATIO]
        })

    class Card:
        # Used for checking the card amount
        MAX_AMOUNT = 5
        NOT_SELECTED = PixelDef("0xC8C8C8", Position.C, AspectRatio.U, "Card.Not_Selected", {
            Resolution.FHD: [598, 625, Offset.NONE],
            Resolution.QHD: [804, 833, Offset.NONE]
        })

        # Used for adjusting the card amount
        FIRST_STAGE = PixelDef("", Position.C, AspectRatio.U, "Card.FIRST_STAGE", {
            Resolution.FHD: [659, 819, Offset.CARD_SCREEN_RATIO],
            Resolution.QHD: [902, 1091, Offset.CARD_SCREEN_RATIO]
        })
        SCREEN = PixelDef("0x00CC0D", Position.R, AspectRatio.U, "Card.SCREEN", {
            Resolution.FHD: [1560, 940, 2560, 1080, Offset.NONE],
            Resolution.QHD: [2440, 1300, 3440, 1440, Offset.NONE]
        })
        REMOVE = PixelDef("",         Position.L, AspectRatio.U, "Card.REMOVE", {
            Resolution.FHD: [412, 184, Offset.CARD_SCREEN_RATIO],
            Resolution.QHD: [563, 245, Offset.CARD_SCREEN_RATIO]
        })
        ADD = PixelDef("",         Position.L, AspectRatio.U, "Card.ADD", {
            Resolution.FHD: [723, 316, Offset.CARD_SCREEN_RATIO],
            Resolution.QHD: [981, 421, Offset.CARD_SCREEN_RATIO]
        })
        CHANGE = PixelDef("",         Position.C, AspectRatio.U, "Card.CHANGE", {
            Resolution.FHD: [1268, 445, Offset.NONE],
            Resolution.QHD: [1704, 593, Offset.NONE]
        })
        INVALID = PixelDef("0xC01C00", Position.R, AspectRatio.U, "Card.INVALID", {
            Resolution.FHD: [1362, 1006, 1845, 1043, Offset.NONE],
            Resolution.QHD: [2628, 1349, 3153, 1396, Offset.NONE],
        })

    class Toggle:
        BURNOUT = PixelDef("0x55AD00", Position.C, AspectRatio.U, "Toggle.BURNOUT", {
            Resolution.FHD: [2050, 700, Offset.NONE],
            Resolution.QHD: [2755, 933, Offset.NONE]
        })
        PURSUIT = PixelDef("0x323232", Position.C, AspectRatio.U, "Toggle.PURSUIT", {
            Resolution.FHD: [2030, 700, Offset.NONE],
            Resolution.QHD: [2728, 933, Offset.NONE]
        })
        RANDOM_ENEMY = PixelDef("0x55AD00", Position.L, AspectRatio.U, "Toggle.RANDOM_ENEMY", {
            Resolution.FHD: [624, 1026, Offset.NONE],
            Resolution.QHD: [838, 1368, Offset.NONE]
        })

    class Preset:
        FIRST_CARD_NAME = PixelDef("",         Position.C, AspectRatio.U, "Preset.FIRST_CARD_NAME", {
            Resolution.FHD: [554,  889, Offset.NONE],
            Resolution.QHD: [755, 1192, Offset.NONE]
        })
        CONFIG = PixelDef("0xFFFFFF", Position.L, AspectRatio.U, "Preset.CONFIG", {
            Resolution.FHD: [450, 1030, Offset.NONE],
            Resolution.QHD: [605, 1373, Offset.NONE]
        })
        # The same buttons with their German labels.
        CONFIG_DE = PixelDef("0xFFFFFF", Position.L, AspectRatio.U, "Preset.CONFIG_DE", {
            Resolution.FHD: [399, 1023, Offset.NONE],
            Resolution.QHD: [532, 1364, Offset.NONE]
        })
        DEPLOY = PixelDef("0x666666", Position.R, AspectRatio.U, "Preset.DEPLOY", {
            Resolution.FHD: [2363, 1016, Offset.NONE],
            Resolution.QHD: [3175, 1355, Offset.NONE]
        })
        DEPLOY_DE = PixelDef("0x666666", Position.R, AspectRatio.U, "Preset.DEPLOY_DE", {
            Resolution.FHD: [2383, 1028, Offset.NONE],
            Resolution.QHD: [3204, 1371, Offset.NONE]
        })

        @classmethod
        def Config(cls) -> PixelDef:
            return GameLabel(cls.CONFIG, cls.CONFIG_DE)

        @classmethod
        def Deploy(cls) -> PixelDef:
            return GameLabel(cls.DEPLOY, cls.DEPLOY_DE)

    # =======================================
    # StageTypeSelect
    # =======================================

    @classmethod
    def Orchestrator(cls):
        gameState = State.GetInstance()

        selectedTypeID = int(gameState.GetStageTypeID())
        selectedStageID = int(gameState.GetStageID())
        selectedBatteryRuns = gameState.GetBatteryRuns()
        selectedNHRuns = gameState.GetNotoriousRuns()

        Logger.Log("-> Orchestrator Start", LogLevel.INFO)
        cls.SelectStage(selectedTypeID, selectedStageID)
        preset = BattleMaster.LoadPreset(StageTeams.TeamFor(selectedTypeID, selectedStageID))

        try:
            match selectedTypeID:
                case StageType.EXPERT_CHALLENGE:
                    farmed = cls.RunExpertChallenge(selectedTypeID, selectedBatteryRuns, preset)
                case StageType.NOTORIOUS_HUNT:
                    farmed = cls.RunNotoriousHunt(selectedStageID, selectedNHRuns, preset)
                case StageType.AREA_PATROL:
                    farmed = cls.RunAreaPatrol(selectedTypeID, selectedBatteryRuns, preset)
                case _:
                    farmed = cls.RunCombatSim(selectedTypeID, selectedBatteryRuns, preset)
        finally:
            GlobalReport.EndCombat()

        if not farmed:
            Logger.Log("Combat-Macro did not complete the stage, Bounty not marked.", LogLevel.INFO)
            return
        Bounty.MarkFarmed(selectedTypeID, selectedStageID)
        Logger.Log("Combat-Macro is done.", LogLevel.INFO)
        Logger.Log("<- Orchestrator End", LogLevel.INFO)

    # Each run_* returns True only when every battle finished its runs (DoFarming = 1)

    @classmethod
    def RunExpertChallenge(cls, selectedTypeID, selectedBatteryRuns, preset):
        denomSplitBatteryRuns = cls.SortBatteryRuns(selectedBatteryRuns)

        for denomRuns in denomSplitBatteryRuns:
            currentDenom = denomRuns[0]
            runsPerDenom = len(denomRuns)

            cls.ToggleBurnout(currentDenom)
            cls.ClickOnNextHIA()
            cls.IsInMaintenanceWarningScreen()

            GlobalReport.SetCombatBatteryPerRun(currentDenom)
            with Uninterruptible("Farming"):
                if not cls.PrepareAndDeploy(preset):
                    return False
                Logger.Log("Starting Expert Challenge Loop!", LogLevel.INFO)

                farmed = cls.IsFarmingCompleted(Battle.DoFarming(selectedTypeID, runsPerDenom))
                Logger.Log("Expert Challenge Loop Ended!", LogLevel.INFO)
            if not farmed:
                return False
        return True

    @classmethod
    def RunNotoriousHunt(cls, selectedStageID, selectedNHRuns, preset):
        cls.EnablePursuitOfTheDepths()
        cls.ClickOnNextHIA()
        cls.IsInMaintenanceWarningScreen()

        GlobalReport.StartCombat()
        if not cls.ResolveRestoreBattery():
            return False
        cls.ClickOnNoReward()
        with Uninterruptible("Farming"):
            cls.SelectTeam(preset)
            cls.DeployTeam()
            Logger.Log("Starting Notorious Hunt Loop!", LogLevel.INFO)
            farmed = cls.IsFarmingCompleted(NotoriousHunt.DoNotoriousHunt(selectedStageID, selectedNHRuns))
            NotoriousHunt.ClaimNotoriousHuntRewards()
        Logger.Log("Notorious Hunt Loop Ended!", LogLevel.INFO)
        return farmed

    @classmethod
    def RunAreaPatrol(cls, selectedTypeID, selectedBatteryRuns, preset):
        denomDisc = StageDatabase.GetInstance().GetEnergyStepByType(StageType.AREA_PATROL)

        cls.ClickOnNextHIA()
        cls.IsInMaintenanceWarningScreen()

        GlobalReport.SetCombatBatteryPerRun(denomDisc)
        with Uninterruptible("Farming"):
            if not cls.PrepareAndDeploy(preset):
                return False
            Logger.Log("Starting Area Patrol Loop!", LogLevel.INFO)
            farmed = cls.IsFarmingCompleted(Battle.DoFarming(selectedTypeID, len(selectedBatteryRuns)))
        Logger.Log("Area Patrol Loop Ended!", LogLevel.INFO)
        return farmed

    @classmethod
    def RunCombatSim(cls, selectedTypeID, selectedBatteryRuns, preset):
        denomSplitBatteryRuns = cls.SortBatteryRuns(selectedBatteryRuns)
        for denomRuns in denomSplitBatteryRuns:

            # When loaded in -> enable random enemy for extra energy
            cls.EnableRandomEnemy()
            # select the appropriate Card amount
            currentDenom = denomRuns[0]
            runsPerDenom = len(denomRuns)
            batteryPerCard = StageDatabase.GetInstance().GetEnergyStepByType(selectedTypeID)
            cls.SelectCards(int(currentDenom / batteryPerCard))

            cls.ClickOnNextHIA()
            cls.IsInMaintenanceWarningScreen()

            GlobalReport.SetCombatBatteryPerRun(currentDenom)
            # change team on only the first combat loop, then start combat
            with Uninterruptible("Farming"):
                if not cls.PrepareAndDeploy(preset):
                    return False
                # combat loop
                Logger.Log("Starting Farming Loop!", LogLevel.INFO)
                farmed = cls.IsFarmingCompleted(Battle.DoFarming(selectedTypeID, runsPerDenom))
            Logger.Log("Farming Loop Ended!", LogLevel.INFO)
            if not farmed:
                return False
        return True

    # Clicks through the restore-battery screen when it shows up; False when the run must be aborted
    @classmethod
    def ResolveRestoreBattery(cls):
        return BatteryCheck.ResolveRestore(cls.ClickOnNextHIA) != 2

    @classmethod
    def PrepareAndDeploy(cls, preset):
        if not cls.ResolveRestoreBattery():
            return False
        cls.SelectTeam(preset)
        cls.DeployTeam()
        return True

    # Battle.do_farming / NotoriousHunt.do_notorious_hunt return 1 (completed), 2 (gave up after dying),
    # 3 (stopped by the manager's run time limit) or None (battle never started)
    @staticmethod
    def IsFarmingCompleted(farmingResult):
        if farmingResult == 1:
            return True
        if farmingResult is None:
            Logger.Log("The battle never started.", LogLevel.ERROR)
        elif farmingResult == 3:
            Logger.Log("Farming stopped early by the manager's run time limit.", LogLevel.WARN)
        else:
            Logger.Log("The team gave up after dying.", LogLevel.WARN)
        return False

    @classmethod
    def OrchestratorUntilExhausted(cls):
        gameState = State.GetInstance()

        Logger.Log("-> Orchestrator_UntilExhausted Start", LogLevel.INFO)

        selectedTypeID = int(gameState.GetStageTypeID())
        selectedStageID = int(gameState.GetStageID())

        if not StageTypeDatabase.GetInstance().PresetAllowed(selectedTypeID):
            Logger.Log("EXPERT CHALLENGE or NOTORIOUS HUNT: Not possible.", LogLevel.INFO)
            return

        cls.SelectStage(selectedTypeID, selectedStageID)
        preset = BattleMaster.LoadPreset(StageTeams.TeamFor(selectedTypeID, selectedStageID))

        try:
            if selectedTypeID == StageType.AREA_PATROL:
                denomDiscs = StageDatabase.GetInstance().GetEnergyStepByType(StageType.AREA_PATROL)
                GlobalReport.SetCombatBatteryPerRun(denomDiscs)
                cls.ClickOnNextHIA()
                cls.IsInMaintenanceWarningScreen()

                if BatteryCheck.CheckRestoreBatteryScreen():
                    return
                with Uninterruptible("Farming"):
                    cls.SelectTeam(preset)
                    cls.DeployTeam()
                    Logger.Log("Starting Area Patrol Loop!", LogLevel.INFO)
                    if cls.IsFarmingCompleted(Battle.DoFarming(selectedTypeID, 9999)):
                        Bounty.MarkFarmed(selectedTypeID, selectedStageID)
                Logger.Log("Area Patrol Loop Ended!", LogLevel.INFO)
            else:
                # When loaded in -> enable random enemy for extra energy
                cls.EnableRandomEnemy()
                GlobalReport.StartCombat()
                batteryPerCard = StageDatabase.GetInstance().GetEnergyStepByType(selectedTypeID)
                for index in range(1, 3):
                    cls.RequireHIACombatSimStageScreen()
                    Logger.Log(f"LOOP {index}", LogLevel.DEBUG)
                    # select the appropriate Card amount
                    if index == 1:
                        denom = 100
                        cls.SelectCards(int(denom / batteryPerCard))
                    else:
                        denom = cls.SelectMaxCards() * batteryPerCard
                        if denom == 0:
                            continue
                    Logger.Log(f"Denom {denom}", LogLevel.DEBUG)
                    GlobalReport.SetCombatBatteryPerRun(denom)

                    cls.ClickOnNextHIA()
                    cls.IsInMaintenanceWarningScreen()

                    if BatteryCheck.CheckRestoreBatteryScreen():
                        Logger.Log("Detected Restore Battery Screen.", LogLevel.WARN)
                        continue

                    # change team on only the first combat loop
                    with Uninterruptible("Farming"):
                        cls.SelectTeam(preset)
                        cls.DeployTeam()

                        # combat loop
                        Logger.Log(f"Starting Farming Loop! with {denom}", LogLevel.DEBUG)
                        if cls.IsFarmingCompleted(Battle.DoFarming(selectedTypeID, 100)):
                            Bounty.MarkFarmed(selectedTypeID, selectedStageID)
                    Logger.Log(f"Farming Loop Ended! for {denom}", LogLevel.DEBUG)
        finally:
            GlobalReport.EndCombat()
        Logger.Log("<- Orchestrator_UntilExhausted End", LogLevel.DEBUG)

    # =======================================
    # SelectStage
    # =======================================
    @classmethod
    def SelectStage(cls, selectedTypeID, selectedStageID):
        Logger.Log("--> SelectStage Start", LogLevel.INFO)
        match selectedTypeID:
            case StageType.AREA_PATROL:
                Logger.Log("++++ Selecting Area Patrol", LogLevel.INFO)
                Compendium.ClickOnCompendiumOption(TrainingOptions.AREA_PATROL)

                Logger.Log("++++ Selecting Area Patrol - StageType and Stage", LogLevel.INFO)
                CompendiumStageSelect.ClickOnTrainingStageType(selectedTypeID, selectedStageID)
            case (StageType.BASIC_MATERIAL
                  | StageType.AGENT_PROMOTION
                  | StageType.WENGINE_MODIFICATION
                  | StageType.AGENT_SKILL):
                Logger.Log("++++ Selecting Combat Simulation", LogLevel.INFO)
                Compendium.ClickOnCompendiumOption(TrainingOptions.COMBAT_SIMULATION)

                Logger.Log("++++ Selecting Combat Simulation - StageType", LogLevel.INFO)
                CompendiumStageSelect.ClickOnTrainingStageType(selectedTypeID, selectedStageID)

                Logger.Log("++++ Selecting Combat Simulation - Stage", LogLevel.INFO)
                cls.NavCombatSimulationStage(selectedTypeID, selectedStageID)
            case StageType.NOTORIOUS_HUNT:
                Logger.Log("++++ Selecting Notorious Hunt", LogLevel.INFO)
                Compendium.ClickOnCompendiumOption(TrainingOptions.NOTORIOUS_HUNT)

                Logger.Log("++++ Selecting Notorious Hunt - StageType and Stage", LogLevel.INFO)
                CompendiumStageSelect.ClickOnNotoriousHuntStageType(selectedStageID)
            case StageType.EXPERT_CHALLENGE:
                Logger.Log("++++ Selecting Expert Challenge", LogLevel.INFO)
                Compendium.ClickOnCompendiumOption(TrainingOptions.EXPERT_CHALLENGE)

                Logger.Log("++++ Selecting Expert Challenge - StageType and Stage", LogLevel.INFO)
                CompendiumStageSelect.ClickOnTrainingStageType(selectedTypeID, selectedStageID)
            case _:
                raise RuntimeError(f"StageTypeSelect selectedTypeID: {selectedTypeID} wasn't found")
        Logger.Log("<-- SelectStage End", LogLevel.DEBUG)
