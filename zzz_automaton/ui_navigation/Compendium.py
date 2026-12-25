from automaton_commons.LibCommon import Click, FindExclamation, GridCell
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.Constants import CombatOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


class Compendium:
    CLOSE_BUTTON = PixelDef("0x991400", Position.C, AspectRatio.U, "Compendium.CLOSE_BUTTON", {
        Resolution.FHD: [2080, 251, Offset.NONE],
        Resolution.QHD: [2795, 335, Offset.NONE]
    })
    # Some accounts have no Primer tab, and then the other four tabs are wider. Each layout has a black gap
    # between two tabs where the other layout has the inside of a tab, so the gap tells them apart.
    FOUR_TABS_GAP = PixelDef("0x000000", Position.C, AspectRatio.U, "Compendium.FOUR_TABS_GAP", {
        Resolution.FHD: [1721, 197, 1732, 205, Offset.NONE],
        Resolution.QHD: [2309, 262, 2322, 274, Offset.NONE]
    })
    FIVE_TABS_GAP = PixelDef("0x000000", Position.C, AspectRatio.U, "Compendium.FIVE_TABS_GAP", {
        Resolution.FHD: [1393, 197, 1402, 205, Offset.NONE],
        Resolution.QHD: [1871, 262, 1882, 274, Offset.NONE]
    })

    class FiveTabs:
        PRIMER = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FiveTabs.PRIMER", {
            Resolution.FHD: [1050, 139, 1215, 214, Offset.NONE],
            Resolution.QHD: [1400, 185, 1620, 285, Offset.NONE]
        })
        ERRANDS = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FiveTabs.ERRANDS", {
            Resolution.FHD: [1230, 139, 1403, 214, Offset.NONE],
            Resolution.QHD: [1640, 185, 1870, 285, Offset.NONE]
        })
        TRAINING = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FiveTabs.TRAINING", {
            Resolution.FHD: [1418, 139, 1590, 214, Offset.NONE],
            Resolution.QHD: [1890, 185, 2120, 285, Offset.NONE]
        })
        COMBAT = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FiveTabs.COMBAT", {
            Resolution.FHD: [1605, 139, 1778, 214, Offset.NONE],
            Resolution.QHD: [2140, 185, 2370, 285, Offset.NONE]
        })
        TACTICS = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FiveTabs.TACTICS", {
            Resolution.FHD: [1793, 139, 1965, 214, Offset.NONE],
            Resolution.QHD: [2390, 185, 2620, 285, Offset.NONE]
        })

    class FourTabs:
        ERRANDS = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FourTabs.ERRANDS", {
            Resolution.FHD: [1028, 139, 1252, 214, Offset.NONE],
            Resolution.QHD: [1384, 185, 1683, 285, Offset.NONE]
        })
        TRAINING = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FourTabs.TRAINING", {
            Resolution.FHD: [1263, 139, 1487, 214, Offset.NONE],
            Resolution.QHD: [1697, 185, 1996, 285, Offset.NONE]
        })
        COMBAT = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FourTabs.COMBAT", {
            Resolution.FHD: [1497, 139, 1721, 214, Offset.NONE],
            Resolution.QHD: [2010, 185, 2309, 285, Offset.NONE]
        })
        TACTICS = PixelDef("0xDFB917", Position.C, AspectRatio.U, "Compendium.FourTabs.TACTICS", {
            Resolution.FHD: [1732, 139, 1956, 214, Offset.NONE],
            Resolution.QHD: [2322, 185, 2621, 285, Offset.NONE]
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

    # With the compendium open, the tab defs of the layout on screen
    @classmethod
    def Tabs(cls):
        if IsInScreen(cls.FOUR_TABS_GAP, 50, 10):
            return cls.FourTabs
        return cls.FiveTabs

    # Clicks the tab until it shows as open. The layout is read on every try: the tab bar may still be coming in.
    @classmethod
    def _ClickOnTab(cls, name: str) -> None:
        while True:
            tab = getattr(cls.Tabs(), name)
            if IsInScreen(tab, 50, 10):
                return
            Click(tab)

    @classmethod
    def ClickOnPrimerTab(cls):
        Logger.Log("+=+=+ ClickOnPrimer +=+=+", LogLevel.DEBUG)
        if cls.Tabs() is cls.FourTabs:
            Logger.Log("This account has no Primer tab", LogLevel.DEBUG)
            return
        cls._ClickOnTab("PRIMER")

    @classmethod
    def ClickOnErrandsTab(cls):
        Logger.Log("+=+=+ ClickOnErrands +=+=+", LogLevel.DEBUG)
        cls._ClickOnTab("ERRANDS")

    @classmethod
    def ClickOnTrainingTab(cls):
        Logger.Log("+=+=+ ClickOnTraining +=+=+", LogLevel.DEBUG)
        cls._ClickOnTab("TRAINING")

    @classmethod
    def ClickOnCombatTab(cls):
        Logger.Log("+=+=+ ClickOnCombat +=+=+", LogLevel.DEBUG)
        cls._ClickOnTab("COMBAT")

    @classmethod
    def ClickOnTacticsTab(cls):
        Logger.Log("+=+=+ ClickOnTacticsTab +=+=+", LogLevel.DEBUG)
        cls._ClickOnTab("TACTICS")

    # ============================================
    # Navigate compendium left side bar (options)
    # ============================================

    @classmethod
    def GetCompendiumOption(cls, position):
        Logger.Log("+=+=+ GetCompendiumOption +=+=+", LogLevel.VERYVERBOSE)

        optionButton = GridCell(cls.OPTION.Get(), 1, position, 0, Offset.COMP_OPTION_Y.Get())
        optionButton.SetName("OPTION_" + str(position))
        return optionButton

    # False when the option does not show as selected
    @classmethod
    def ClickOnCompendiumOption(cls, position) -> bool:
        Logger.Log("+=+=+ ClickOnCompendiumOption +=+=+", LogLevel.DEBUG)
        optionButton = cls.GetCompendiumOption(position)
        Click(optionButton, 200)
        isSelected = bool(optionButton.Wait(1000))
        Sleep(200)
        return isSelected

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
    def _ClaimEndgameMode(cls, option: int, reportName: str) -> None:
        if not cls.ClickOnCompendiumOption(option):
            GlobalReport.AddItem("failed", reportName, Report.ENDGAME_NOT_OPENED)
            return
        if not FindExclamation(cls.Combat.OPTION_1, 1000):
            GlobalReport.AddItem("nothing", reportName, Report.NOTHING_TO_CLAIM)
            return
        Click(cls.Combat.CHALLENGE_REWARDS, 200)
        if not DryRun.Skip(f"claim the {reportName}", cls.Combat.CLAIM_ALL):
            Click(cls.Combat.CLAIM_ALL, 200)
        # The reward popup would swallow the click on the next mode
        BackToScreen(Compendium.CLOSE_BUTTON, 10, 500, 0, "", "", 10)
        GlobalReport.AddItem("done", reportName)

    @classmethod
    def ClaimWeeklyEndgame(cls):
        Logger.Log("---> ClaimWeeklyEndgame Start", LogLevel.DEBUG)

        if FindExclamation(cls.Tabs().COMBAT):
            Compendium.ClickOnCombatTab()
            Sleep(300)
            cls._ClaimEndgameMode(CombatOptions.SHIYU_DEFENSE, Report.SHIYU_DEFENSE)
            cls._ClaimEndgameMode(CombatOptions.DEADLY_ASSAULT, Report.DEADLY_ASSAULT)
            BackToScreen(Compendium.CLOSE_BUTTON, 10, 500, 0, "", "", 10)
            Sleep(200)
        else:
            GlobalReport.AddItem("nothing", Report.SHIYU_DEFENSE, Report.NOTHING_TO_CLAIM)
            GlobalReport.AddItem("nothing", Report.DEADLY_ASSAULT, Report.NOTHING_TO_CLAIM)
        Logger.Log("<--- ClaimWeeklyEndgame End", LogLevel.DEBUG)
