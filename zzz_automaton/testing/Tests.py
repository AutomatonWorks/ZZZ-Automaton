import itertools
import sys

from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.LibCommon import Click, SendKey, TestClick
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameClientSize, Position
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, OpenByKey
from automaton_commons.types.PixelColor import PixelColor
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton import Constants
from zzz_automaton.battle import PostBattle as post_battle_module
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.Constants import CombatSimIndex, TrainingOptions
from zzz_automaton.gui.StageSelectLogic import RoundBattery
from zzz_automaton.hollow_zero.HollowZero import HollowZero
from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.maze.MazeVisionWalk import MazeVisionWalk
from zzz_automaton.hollow_zero.MazeCombat import MazeCombat
from zzz_automaton.login.LoginManager import LoginManager
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.stage_select.LibStageSelect import LibStageSelect
from zzz_automaton.stage_select.StageSelect import StageSelect
from zzz_automaton.testing.HZBoardDiagnostic import HZBoardDiagnostic
from zzz_automaton.testing.LockTest import LockTest
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import NotoriousHuntID, StageType, StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.compendium_tabs.CompendiumStageSelect import CompendiumStageSelect
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock

# =======================================
# What the HOTKEY calls
# =======================================


# Dev hotkey (TestFunctionHK, PgDn by default, dev mode only): scratch code for quick iteration.
def TestFunction() -> None:
    # MazeCombat.WalkToEnemies()
    # Battle.DoBattle(Team.REMIELLE)
    # Death flow: edit these, press the hotkey once inside the battle
    typeID = StageType.AGENT_SKILL
    stageID = NotoriousHuntID.DEAD_END_BUTCHER  # only read for Notorious Hunt
    TestDeathFlow(typeID, stageID)


def _StandStill():
    pass


# Runs the real battle loop of a stage type, 1 run, with a team that does nothing: every death goes
# through the real rewind/give-up handling until it gives up or the run is won.
def TestDeathFlow(typeID, stageID):
    Logger.Log(f"TEST death flow: type {typeID}, stage {stageID}, leftover deathCounter {post_battle_module.deathCounter}", LogLevel.INFO)
    BattleMaster.PRE_BATTLE_FN = _StandStill
    BattleMaster.MAIN_LOOP_FN = _StandStill

    if typeID == StageType.NOTORIOUS_HUNT:
        result = NotoriousHunt.DoNotoriousHunt(stageID, 1, 1, False)
    else:
        result = Battle.DoFarming(typeID, 1)
    Logger.Log(f"TEST death flow: result = {result} (1 completed, 2 gave up, None never back in battle)", LogLevel.INFO)


def TestPixel(pixel):
    # GetAspectRatio()
    size = GetGameClientSize()
    Logger.Log(f"----- Width: {size[0]} Height: {size[1]}", LogLevel.VERBOSE)
    if round(size[0] / size[1], 3) == 1.778:
        Logger.Log("----- Aspect Ratio: Wide", LogLevel.VERBOSE)
    else:
        Logger.Log("----- Aspect Ratio: Ultrawide", LogLevel.VERBOSE)

    # ScaleResolution(c[0], c[1])
    c = pixel.GetCoords()
    scaleFactor = size[1] / 1080
    Logger.Log(f"----- Scaling coordinates [{c[0]}, {c[1]}] by a factor of {scaleFactor}", LogLevel.VERBOSE)
    scaledX = round(c[0] * 1)
    scaledY = round(c[1] * scaleFactor)
    Logger.Log(f"----- Scaled coordinates: [{scaledX}, {scaledY}]", LogLevel.VERBOSE)

    # TestClick([scaledX, scaledY])
    TestClick(LoginManager.COGWHEEL)


def TestKeys():
    SendKey(Key.Characters)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.Events)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.Compendium)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.BattlePass)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.Bag)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.ShortcutWheel)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)
    Sleep(1000)
    SendKey(Key.Function)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)

# =======================================
# Test Collections
# =======================================


def RunOnlyInGameTests():
    TestAllClickOnStageType()
    TestNavCombatSimAll()

    GuiBridge.Alert("Testing Complete")


def RunAllInGameTests():
    RunAllNormalTests()
    TestAllClickOnStageType()
    TestNavCombatSimAll()

    GuiBridge.Alert("Testing Complete")


def RunAllNormalTests():
    TestRounding()
    TestBatteryToArrayBurnouts()
    TestValidateLogLevel()
    TestValidKey()
    TestLocks()

# =======================================
# State Tests
# =======================================


# shows the current state for selected stage options at any given moment
def TestPrintState():
    gameState = State.GetInstance()

    Logger.Log(gameState.ToString(), LogLevel.DEBUG)


def TestLocks():
    LockTest.TestLocksStatus()
    LockTest.RunAll()


def TestRounding():
    gameState = State.GetInstance()

    Logger.Log("==== Test Rounding =================================", LogLevel.DEBUG)

    gameState.SetStageTypeID(StageType.AREA_PATROL)
    Logger.Log("==== AREA_PATROL ==== Full Auto 0 === Unlock ===", LogLevel.DEBUG)
    gameState.SetInteractiveAuto(0)
    Lock.ReleaseLock(Lock.DAILIES)
    testsRC1 = [  # Expected - Input
        [60, 40], [60, 60], [60, 80],
        [60, 115], [120, 120], [120, 140],
        [120, 170], [180, 180], [180, 200],
        [180, 230], [240, 240], [240, 260],
        [240, 290], [300, 300], [300, 320],
        [300, 350],
    ]
    for expected, amount in testsRC1:
        Logger.Log(f"Assert {expected}: " + ("Success" if (expected == RoundBattery(amount)) else "Fail"), LogLevel.DEBUG)

    Logger.Log("==== AREA_PATROL ==== Full Auto 1 ==== lock ====", LogLevel.DEBUG)
    gameState.SetInteractiveAuto(1)
    Lock.UpdateLock(Lock.DAILIES)
    for expected, amount in testsRC1:
        Logger.Log(f"Assert {expected}: " + ("Success" if (expected == RoundBattery(amount)) else "Fail"), LogLevel.DEBUG)

    Logger.Log("==== AREA_PATROL ==== Full Auto 1 === unlock ===", LogLevel.DEBUG)
    gameState.SetInteractiveAuto(1)
    Lock.ReleaseLock(Lock.DAILIES)
    testsRC2 = [  # Expected - Input
        [0, 0], [40, 60], [40, 80],
        [100, 115], [100, 120], [100, 140],
        [160, 170], [160, 180], [160, 200],
        [220, 230], [220, 240], [220, 260],
        [280, 290], [280, 300], [280, 320],
        [340, 350],
    ]
    for expected, amount in testsRC2:
        Logger.Log(f"Assert {expected}: " + ("Success" if (expected == RoundBattery(amount)) else "Fail"), LogLevel.DEBUG)

    gameState.SetStageTypeID(StageType.BASIC_MATERIAL)
    Logger.Log("===== BASIC_MATERIAL ===============================", LogLevel.DEBUG)
    testsBM1 = [  # Expected - Input
        [20, 9], [20, 39], [60, 60], [60, 61],
        [100, 115], [120, 120], [120, 120],
        [160, 170], [180, 180], [180, 199],
        [220, 230], [240, 240], [240, 250],
        [240, 240], [300, 300], [300, 310],
        [340, 350],
    ]
    for expected, amount in testsBM1:
        Logger.Log(f"Assert {expected}: " + ("Success" if (expected == RoundBattery(amount)) else "Fail"), LogLevel.DEBUG)

    gameState.SetStageTypeID(StageType.EXPERT_CHALLENGE)
    Logger.Log("===== EXPERT_CHALLENGE ===============================", LogLevel.DEBUG)
    testsBM1 = [  # Expected - Input
        [40, 39], [40, 60], [40, 60], [40, 40],
        [80, 90], [80, 110], [80, 80], [120, 120],
    ]
    for expected, amount in testsBM1:
        Logger.Log(f"Assert {expected}: " + ("Success" if (expected == RoundBattery(amount)) else "Fail"), LogLevel.DEBUG)

# =======================================
# Compendium related Tests
# =======================================


# FOR TABS
def TestClickOnCompendiumTab():
    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
    Compendium.ClickOnPrimerTab()
    Sleep(1000)
    Compendium.ClickOnErrandsTab()
    Sleep(1000)
    Compendium.ClickOnTrainingTab()
    Sleep(1000)
    Compendium.ClickOnCombatTab()
    Sleep(1000)
    Compendium.ClickOnTacticsTab()


# FOR OPTIONS WITHIN TABS
def TestClickOnCompendiumOptions():
    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
    Compendium.ClickOnPrimerTab()
    for option in range(1, 4):
        Compendium.ClickOnCompendiumOption(option)
    Sleep(500)
    Compendium.ClickOnErrandsTab()
    Sleep(500)
    Compendium.ClickOnTrainingTab()
    for option in range(1, 6):
        Compendium.ClickOnCompendiumOption(option)
    Sleep(500)
    Compendium.ClickOnCombatTab()
    for option in range(1, 7):
        Compendium.ClickOnCompendiumOption(option)
    Sleep(500)
    Compendium.ClickOnTacticsTab()
    for option in range(1, 5):
        Compendium.ClickOnCompendiumOption(option)


# FOR TAB TRAINING
def TestClickOnTrainingStageType(trainingOption=TrainingOptions.COMBAT_SIMULATION):
    stageDB = StageDatabase.GetInstance()

    Constants.testingMode = True

    match trainingOption:
        case TrainingOptions.AREA_PATROL:
            maximum = len(stageDB.GetAllNamesByTypeID(StageType.AREA_PATROL))
        case TrainingOptions.EXPERT_CHALLENGE:
            maximum = len(stageDB.GetAllNamesByTypeID(StageType.EXPERT_CHALLENGE))
        case TrainingOptions.NOTORIOUS_HUNT:
            maximum = len(stageDB.GetAllNamesByTypeID(StageType.NOTORIOUS_HUNT))
        case _:
            maximum = 4  # Basic, AP, Wengine, AS

    # Always reset the list via clicking once on Training Target (since it doesnt matter for this test)
    resetOption = TrainingOptions.TRAINING_TARGET
    # gets into the Training Tab to start testing
    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
    Compendium.ClickOnTrainingTab()

    for index in range(1, maximum + 1):
        Compendium.ClickOnCompendiumOption(trainingOption)
        match trainingOption:
            case TrainingOptions.AREA_PATROL:
                CompendiumStageSelect.ClickOnTrainingStageType(StageType.AREA_PATROL, (maximum - index) + 1)
            case TrainingOptions.EXPERT_CHALLENGE:
                CompendiumStageSelect.ClickOnTrainingStageType(StageType.EXPERT_CHALLENGE, (maximum - index) + 1)
            case TrainingOptions.NOTORIOUS_HUNT:
                CompendiumStageSelect.ClickOnNotoriousHuntStageType((maximum - index) + 1)
            case _:
                # start with 2 since id of BASIC is 2
                CompendiumStageSelect.ClickOnTrainingStageType(index + 1, 1)

        Sleep(100)
        Compendium.ClickOnCompendiumOption(resetOption)
    BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)

    Constants.testingMode = False


# EVERYTHING
def TestAllClickOnStageType():
    TestClickOnTrainingStageType(TrainingOptions.COMBAT_SIMULATION)
    Sleep(1000)
    TestClickOnTrainingStageType(TrainingOptions.AREA_PATROL)
    Sleep(1000)
    TestClickOnTrainingStageType(TrainingOptions.EXPERT_CHALLENGE)
    Sleep(1000)
    TestClickOnTrainingStageType(TrainingOptions.NOTORIOUS_HUNT)

# =======================================
# Auto HollowZero related Tests
# =======================================


def TestHZBossRoute(boss):
    if boss == MazeCombat.VISION_BOSS:
        MazeVisionWalk.Load()
    MazeCombat.route = MazeCombat.BOSS_ROUTES[boss]
    MazeCombat.Run()


# Once inside HZ, just to test map navigation and event handling
def TestHZMazeNavigation():
    MazeNavigation.Run()


def TestHZBoardDiagnostic():
    HZBoardDiagnostic.Run()


def TestHZNavigateToHZ():
    HollowZero.NavigateToHZ()
    HollowZero.SelectHZStage()


# =======================================
# StageSelect related Tests
# =======================================


def TestNavCombatSim(selectedStageTypeID):
    stageTypeDB = StageTypeDatabase.GetInstance()
    stageDB = StageDatabase.GetInstance()

    maximum = stageDB.CountByTypeID(selectedStageTypeID)
    Logger.Log(f"---> TestNavCombatSim for stageTypeID - {stageTypeDB.GetNameByID(selectedStageTypeID)} with {maximum} stages.",
               LogLevel.DEBUG)

    for index in range(1, maximum + 1):
        stageName = stageDB.GetNameByID(selectedStageTypeID, index)
        Logger.Log("==========================================================================", LogLevel.DEBUG)
        Logger.Log(f"Selecting {stageTypeDB.GetNameByID(selectedStageTypeID)} and stage {stageName}.", LogLevel.DEBUG)
        try:
            StageSelect.NavCombatSimulationStage(selectedStageTypeID, index)
        except Exception as e:
            Logger.Log(f"ERROR: {e}", LogLevel.ERROR)
            Logger.Log(f"ERROR with {selectedStageTypeID} stage {index} .", LogLevel.ERROR)


def TestNavCombatSimAll():
    Logger.Log("---> TestNavCombatSimAll", LogLevel.DEBUG)

    for index in range(1, 5):  # BASIC; AP; WENGINE; AS
        currentStageType = index + 1
        OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
        Compendium.ClickOnTrainingTab()
        Compendium.ClickOnCompendiumOption(TrainingOptions.COMBAT_SIMULATION)
        CompendiumStageSelect.ClickOnTrainingStageType(currentStageType, 1)
        if index in (CombatSimIndex.AGENT_PROMOTION, CombatSimIndex.WENGINE_MODIFICATION, CombatSimIndex.AGENT_SKILL):
            TestNavCombatSim(currentStageType)  # do it twice to see if it handles offsets correctly
        TestNavCombatSim(currentStageType)
        BackToScreen(Game.PHONE_CIRCLE, 10, 500, 400)


def TestSelectCards():
    for cardAmount in (0, 20, 0, 40, 0, 60, 0, 80, 0, 100):
        Logger.Log("==========================================================================", LogLevel.DEBUG)
        StageSelect.SelectCards(cardAmount)
        Sleep(500)


def TestSelectTeam():
    Logger.Log("============ TestSelectTeam", LogLevel.DEBUG)
    startTime = TickCount()

    preset = BattleMaster.LoadPreset(Team.YSG2)
    StageSelect.SelectTeam(preset, False)

    preset = BattleMaster.LoadPreset(Team.YSG)
    StageSelect.SelectTeam(preset, False)

    preset = BattleMaster.LoadPreset(Team.MIYABI)
    StageSelect.SelectTeam(preset, False)

    preset = BattleMaster.LoadPreset(Team.REMIELLE)
    StageSelect.SelectTeam(preset, False)
    Logger.Log(f"============ TestSelectTeam - Took: {TickCount() - startTime} ms.", LogLevel.DEBUG)


def TestSelectTeamPreset():
    presetConfigButton = PixelColor("0xFFFFFF", 450, 1030, Position.L, AspectRatio.U, Offset.NONE, "TestSelectTeamPreset")

    for preset in range(1, 22):
        Click(presetConfigButton)
        Sleep(1000)
        LibStageSelect.SelectTeamPreset(preset)
        Sleep(200)
        SendKey("Esc")

# =======================================
# Combat related Tests
# =======================================


def TestCharacterPortrait():
    Logger.Log("============= Testing character portraits =============", LogLevel.VERBOSE)
    for group in [Team.DPS, Team.SUPPORT]:
        for charKey, char in vars(group).items():
            if not hasattr(char, "name"):
                continue
            result = LibBattle.IsCharacter(char)
            Logger.Log(f"{charKey}: " + (">>>>> Yes" if result else "No"), LogLevel.VERBOSE)


def TestBattleEnergy(energyOn=True):
    energyState = "On" if energyOn else "Off"
    Logger.Log("Testing energy energyState: " + energyState, LogLevel.VERBOSE)
    pos1 = Team.Energy.Check(1, energyOn)
    pos2 = Team.Energy.Check(2, energyOn)
    pos3 = Team.Energy.Check(3, energyOn)
    Logger.Log(f"Pos 1 energy is {energyState}: " + ("Yes" if pos1 else "No"), LogLevel.VERBOSE)
    Logger.Log(f"Pos 2 energy is {energyState}: " + ("Yes" if pos2 else "No"), LogLevel.VERBOSE)
    Logger.Log(f"Pos 3 energy is {energyState}: " + ("Yes" if pos3 else "No"), LogLevel.VERBOSE)

# =======================================
# Other
# =======================================


# Test a wide range of values and burnout scenarios for BatteryToArray
def TestBatteryToArrayBurnouts():
    testCases = [
        {"value": 0, "burnout": 1},
        {"value": 40, "burnout": 1},
        {"value": 80, "burnout": 1},
        {"value": 120, "burnout": 1},
        {"value": 160, "burnout": 1},
        {"value": 200, "burnout": 1},
        {"value": 240, "burnout": 1},
        {"value": 280, "burnout": 1},
        {"value": 320, "burnout": 1},
        {"value": 400, "burnout": 1},
        {"value": 40, "burnout": 3},
        {"value": 80, "burnout": 3},
        {"value": 120, "burnout": 3},
        {"value": 160, "burnout": 3},
        {"value": 200, "burnout": 3},
        {"value": 240, "burnout": 3},
        {"value": 280, "burnout": 3},
        {"value": 320, "burnout": 3},
        {"value": 400, "burnout": 3},
        {"value": 0, "burnout": 3},
    ]
    for test in testCases:
        value = test["value"]
        burnout = test["burnout"]
        runs = StageDatabase.GetInstance().SplitEnergy(value, StageType.EXPERT_CHALLENGE, burnout)
        Logger.Log(f"Test: value={value}, burnout={burnout}", LogLevel.DEBUG)
        Logger.Log(runs, LogLevel.DEBUG)


def GetAHKVersion():
    Logger.Log(sys.version, LogLevel.DEBUG)

# =======================================
# Outpost nav testing
# =======================================


def OutPostPresetLoopTest():
    # Start in the outpost commission screen
    for index in itertools.count(1):
        Logger.Log(f"=============== Starting TEST iteration {index} !!!!", LogLevel.INFO)

        preset = 0
        if (index % 2) == 0:
            preset = 15
        else:
            preset = 13

        if Outposts.IsInIntelBoard():
            Outposts.ResetCommissions()
            Outposts.ClickOnFirstCommission()
            Sleep(200)
            stage = Outposts.DetectEnemy()
            # If no enemy was detected via OCR, proceed along via default settings
            stage = stage if stage else Outposts.CreateDefaultStage()
            # Sleep(300)
            Outposts.AcceptCommission(stage)
            if (not Outposts.AcceptFailed()) and Back.NORMAL.Wait(10000):
                Logger.Log("----- ", LogLevel.DEBUG)
                StageSelect.ClickOnNextHIA()
                StageSelect.Preset.Config().Wait(1000)
                Click(StageSelect.Preset.Config(), 350)
                StageSelect.Preset.Deploy().Wait(5000)
                Sleep(500)  # Wait until list can be scrolled
                StageSelect.SelectTeamPreset(preset)
                Click(StageSelect.Preset.Deploy(), 50)
                # Sleep(500)
                Outposts.BackToIntelBoard(50)

# =======================================
# Validation tests
# =======================================


def TestValidateLogLevel():
    testLevels = [
        "verbose",
        "DEBUG",
        "info",
        "Warn",
        "ERROR",
        "fatal",
        "invalid",
        "",
        "  debug  ",
        123, {},
        "VERBOSE",
        [], lambda *_: TestFunction(),
    ]

    for testLevel in testLevels:
        validated = IniValidator.ValidateLogLevel(testLevel)
        Logger.Log("Testing level input: " + validated, LogLevel.DEBUG)


# Returns the minimum PixelSearch variation needed for colorB to match colorA.
# Variation is the maximum per-channel difference across R, G, B.
# Useful for calibrating variation values when defining PixelColor/PixelDef entries.
# Example: ColorVariation(0x313131, 0x323232) -> 1
def ColorVariation(colorA, colorB):
    colorA = int(colorA, 0) if isinstance(colorA, str) else colorA
    colorB = int(colorB, 0) if isinstance(colorB, str) else colorB
    rA = (colorA >> 16) & 0xFF
    gA = (colorA >>  8) & 0xFF
    bA =  colorA        & 0xFF
    rB = (colorB >> 16) & 0xFF
    gB = (colorB >>  8) & 0xFF
    bB =  colorB        & 0xFF

    variation = max(abs(rA - rB), abs(gA - gB), abs(bA - bB))

    Logger.Log(
        f"ColorVariation(0x{colorA:06X}, 0x{colorB:06X}) = {variation} (dR={abs(rA - rB)}, dG={abs(gA - gB)}, dB={abs(bA - bB)})",
        LogLevel.DEBUG
    )
    return variation


def TestValidKey():
    testKeys = [
        "A", "Z", "a", "z", "M", "m",        # letters
        "0", "9", "5", "10",                # digits (10 invalid)
        "F1", "F12", "F24", "F25", "f3", "f0",  # function keys
        "Tab", "Enter", "Esc", "Space", "Backspace", "Delete", "Insert", "Home", "End", "PgUp", "PgDn", "Pause",
        "PrintScreen", "UnknownKey",  # named keys
        "", " ", "   ", "\\t", "\\n",          # empty and whitespace
        "!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "-", "_", "+", "=", "[", "]", "{", "}", ";", ":", "'", "''",
        "<", ">", ",", ".", "/", "?", "|", "\\\\", '"', "~",
        0, 1, 5, 12, 60, 100, -1,              # numbers
        # objects and functions
        True, False,                       # booleans
        chr(0), chr(127), chr(128),       # control / extended ascii
        "F0", "F25", "f13", "f24",           # edge function keys
    ]

    for i, key in enumerate(testKeys, start=1):
        result = IniValidator.ValidateKey(key, "F1")
        Logger.Log(f"#{i}: {key} => {result}", LogLevel.DEBUG)
