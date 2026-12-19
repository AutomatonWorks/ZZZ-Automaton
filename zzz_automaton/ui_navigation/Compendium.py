from automaton_commons.LibCommon import Click, FindExclamation, GridCell
from automaton_commons.screen.GameInput import MouseMove
from automaton_commons.screen.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.screen.ScreenNav import BackToScreen, IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.DryRun import DryRun
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.Constants import CombatOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Confirm


class Compendium:
    CLOSE_BUTTON = PixelDef("0x991400", Position.C, AspectRatio.U, "Compendium.CLOSE_BUTTON", {
        Resolution.FHD: [2080, 251, Offset.NONE],
        Resolution.QHD: [2795, 335, Offset.NONE]
    })
    PRIMER_TAB = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.PRIMER_TAB", {
        Resolution.FHD: [1050, 139, 1215, 214, Offset.NONE],
        Resolution.QHD: [1400, 185, 1620, 285, Offset.NONE]
    })
    ERRANDS_TAB = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.ERRANDS_TAB", {
        Resolution.FHD: [1230, 139, 1403, 214, Offset.NONE],
        Resolution.QHD: [1640, 185, 1870, 285, Offset.NONE]
    })
    TRAINING_TAB = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.TRAINING_TAB", {
        Resolution.FHD: [1418, 139, 1590, 214, Offset.NONE],
        Resolution.QHD: [1890, 185, 2120, 285, Offset.NONE]
    })
    COMBAT_TAB = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.COMBAT_TAB", {
        Resolution.FHD: [1605, 139, 1778, 214, Offset.NONE],
        Resolution.QHD: [2140, 185, 2370, 285, Offset.NONE]
    })
    TACTICS_TAB = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.TACTICS_TAB", {
        Resolution.FHD: [1793, 139, 1965, 214, Offset.NONE],
        Resolution.QHD: [2390, 185, 2620, 285, Offset.NONE]
    })
    OPTION = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Compendium.OPTION", {
        Resolution.FHD: [520, 360, 720, 407, Offset.NONE],
        Resolution.QHD: [735, 475, 953, 527, Offset.NONE],
    })
    FIRST_GO = PixelDef("",         Position.C, AspectRatio.U, "Compendium.FIRST_GO", {
        Resolution.FHD: [1800, 481, Offset.NONE],
        Resolution.QHD: [2400, 642, Offset.NONE]
    })

    # Temple stuff
    HEAD_TO_TEMPLE = PixelDef("",         Position.C, AspectRatio.U, "Compendium.HEAD_TO_TEMPLE", {
        Resolution.FHD: [1792, 359, Offset.NONE],
        Resolution.QHD: [2408, 479, Offset.NONE]
    })
    AUTO_MANAGING = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Compendium.AUTO_MANAGING", {
        Resolution.FHD: [1700, 760, Offset.NONE],
        Resolution.QHD: [2284, 1013, Offset.NONE]
    })

    class Combat:
        OPTION_1 = PixelDef("", Position.C, AspectRatio.U, "Compendium.OPTION_1", {
            Resolution.FHD: [ 825, 337, 1950, 547, Offset.NONE],
            Resolution.QHD: [1100, 450, 2600, 730, Offset.NONE]
        })
        CHALLENGE_REWARDS = PixelDef("", Position.C, AspectRatio.U, "Compendium.CHALLENGE_REWARDS", {
            Resolution.FHD: [1500, 495, Offset.NONE],
            Resolution.QHD: [2000, 660, Offset.NONE]
        })
        CLAIM_ALL = PixelDef("", Position.C, AspectRatio.U, "Compendium.CLAIM_ALL", {
            Resolution.FHD: [1685, 337, Offset.NONE],
            Resolution.QHD: [2250, 450, Offset.NONE]
        })

    # Tactics Tab
    FREE_TRAINING = PixelDef("", Position.C, AspectRatio.U, "TrainingTarget.FREE_TRAINING", {
        Resolution.FHD: [1080, 871, Offset.NONE],
        Resolution.QHD: [1415, 1165, Offset.NONE]
    })

    # =====================================================
    # Functions to navigate through the compendium top tabs
    # =====================================================

    @classmethod
    def ClickOnPrimerTab(cls):
        Logger.Log("+=+=+ ClickOnPrimer +=+=+", LogLevel.DEBUG)
        # With the compendium open, click on Primer
        while not IsInScreen(cls.PRIMER_TAB, 50, 10):
            Click(cls.PRIMER_TAB)

    @classmethod
    def ClickOnErrandsTab(cls):
        Logger.Log("+=+=+ ClickOnErrands +=+=+", LogLevel.DEBUG)
        # With the compendium open, click on Errands
        while not IsInScreen(cls.ERRANDS_TAB, 50, 10):
            Click(cls.ERRANDS_TAB)

    @classmethod
    def ClickOnTrainingTab(cls):
        Logger.Log("+=+=+ ClickOnTraining +=+=+", LogLevel.DEBUG)
        # With the compendium open, click on Training
        while not IsInScreen(cls.TRAINING_TAB, 50, 10):
            Click(cls.TRAINING_TAB)

    @classmethod
    def ClickOnCombatTab(cls):
        Logger.Log("+=+=+ ClickOnCombat +=+=+", LogLevel.DEBUG)
        # With the compendium open, click on Combat if anything else is active.
        while not IsInScreen(cls.COMBAT_TAB, 50, 10):
            Click(cls.COMBAT_TAB)

    @classmethod
    def ClickOnTacticsTab(cls):
        Logger.Log("+=+=+ ClickOnTacticsTab +=+=+", LogLevel.DEBUG)
        # With the compendium open, click on Tactics if anything else is active.
        while not IsInScreen(cls.TACTICS_TAB, 50, 10):
            Click(cls.TACTICS_TAB)

    # ============================================
    # Navigate compendium left side bar (options)
    # ============================================

    @classmethod
    def GetCompendiumOption(cls, position):
        Logger.Log("+=+=+ GetCompendiumOption +=+=+", LogLevel.VERYVERBOSE)

        optionButton = GridCell(cls.OPTION.Get(), 1, position, 0, Offset.COMP_OPTION_Y.Get())
        optionButton.SetName("OPTION_" + str(position))
        return optionButton

    @classmethod
    def ClickOnCompendiumOption(cls, position):
        Logger.Log("+=+=+ ClickOnCompendiumOption +=+=+", LogLevel.DEBUG)
        optionButton = cls.GetCompendiumOption(position)
        Click(optionButton, 200)
        optionButton.Wait(1000)
        Sleep(200)

    # ============================================
    # Navigate compendium main area (StageType)
    # ============================================

    @classmethod
    def ClickOnCombatStageType(cls, selectedStageID):
        # TODO make dynamic
        # BEWARE ZZZ loves changing UI so it might wise to wait for a third weekly mode to be added first

        Logger.Log("---> ClickOnCombatStageType Start", LogLevel.DEBUG)

        # 1. get into a position where scrolling is possible asap to save time
        MouseMove(GetGameCenter()[0], GetGameCenter()[1])

        # 2. tp to HZ
        firstGoButton = Compendium.FIRST_GO.Get().GetCoords()
        lostVoidGoButton = [firstGoButton[0], firstGoButton[1] + Offset.COMP_BTN_Y.Get() * selectedStageID]
        Click(lostVoidGoButton)

        # If correctly pressed on a GO Button, a tp-confirm should be found
        Confirm.OPTIONS_2.Click(300)

        Logger.Log("<--- ClickOnCombatStageType End", LogLevel.DEBUG)

    @classmethod
    def ClaimWeeklyEndgame(cls):
        Logger.Log("---> ClaimWeeklyEndgame Start", LogLevel.DEBUG)

        if FindExclamation(cls.COMBAT_TAB):
            Compendium.ClickOnCombatTab()
            Sleep(300)
            shiyu = cls.GetCompendiumOption(CombatOptions.SHIYU_DEFENSE)
            Click(shiyu.GetCoords(), 200)
            if FindExclamation(cls.Combat.OPTION_1):
                Click(cls.Combat.CHALLENGE_REWARDS, 200)
                if not DryRun.Skip("claim the Shiyu Defense rewards", cls.Combat.CLAIM_ALL):
                    Click(cls.Combat.CLAIM_ALL, 200)

            deadass = cls.GetCompendiumOption(CombatOptions.DEADLY_ASSAULT)
            Click(deadass.GetCoords(), 200)
            if FindExclamation(cls.Combat.OPTION_1):
                Click(cls.Combat.CHALLENGE_REWARDS, 200)
                if not DryRun.Skip("claim the Deadly Assault rewards", cls.Combat.CLAIM_ALL):
                    Click(cls.Combat.CLAIM_ALL, 200)
            BackToScreen(Compendium.CLOSE_BUTTON, 10, 100, 400, "", "", 10)
            Sleep(200)
        Logger.Log("<--- ClaimWeeklyEndgame End", LogLevel.DEBUG)
