from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, MouseWheel, TestClick
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameCenter,
    GetGameClientOrigin,
    Position,
    Resolution,
)
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton import Constants
from zzz_automaton.Constants import CombatSimIndex
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.compendium_tabs.StageListReader import StageListReader
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.reporting.Report import GlobalReport


# Scrolls the Compendium stage list to a stage and clicks its Go button
class CompendiumStageSelect:
    FIRST_GO_NOTO = PixelDef("",        Position.C, AspectRatio.U, "Compendium.FIRST_GO_NOTO", {
        Resolution.FHD: [1800, 661, Offset.NONE],
        Resolution.QHD: [2400, 882, Offset.NONE]
    })
    DOUBLE_BOOST_Y = PixelDef("0xCC8B00", Position.C, AspectRatio.U, "Compendium.DOUBLE_BOOST_Y", {
        Resolution.FHD: [836, 365, Offset.NONE],
        Resolution.QHD: [1128, 486, Offset.NONE]
    })
    DOUBLE_BOOST_N = PixelDef("0x404040", Position.C, AspectRatio.U, "Compendium.DOUBLE_BOOST_N", {
        Resolution.FHD: [836, 365, Offset.NONE],
        Resolution.QHD: [1128, 486, Offset.NONE]
    })

    @classmethod
    def ClickOnTrainingStageType(cls, selectedTypeID, selectedStageID):
        Logger.Log("---> ClickOnTrainingStageType Start", LogLevel.DEBUG)

        # 1. get into a position where scrolling is possible asap to save time
        MouseMove(GetGameCenter()[0], GetGameCenter()[1])
        firstGoButton = Compendium.FIRST_GO.Get().GetCoords()
        expectedName = cls.ExpectedRowName(selectedTypeID, selectedStageID)

        # 2. read first: the row is often visible already, and then no scroll or settle wait is needed
        line = StageListReader.LocateVisibleLine(expectedName, StageListReader.STAGE_LIST_AREA)
        if not line:
            doubleBoost = cls.DoubleBoostOffset()
            index = cls.GetButtonIndex(selectedTypeID, selectedStageID)
            buttonsPerPage = 2 if doubleBoost > 0 else 3
            cls.ScrollStageList(index, buttonsPerPage, doubleBoost)
            line = StageListReader.LocateStageListLine(expectedName, StageListReader.STAGE_LIST_AREA)

        # 3. click the Go button of the row found by its name
        if not cls.ClickStageRow("ClickOnTrainingStageType", expectedName, line, firstGoButton):
            Sleep(300)
            return

        Logger.Log("<--- ClickOnTrainingStageType End", LogLevel.DEBUG)

    @classmethod
    def ClickOnNotoriousHuntStageType(cls, selectedStageID):
        stageDB = StageDatabase.GetInstance()

        Logger.Log("---> ClickOnNotoriousHuntStageType Start", LogLevel.DEBUG)

        # get into a position where scrolling is possible asap to save time
        MouseMove(GetGameCenter()[0], GetGameCenter()[1])

        firstGoButton = cls.FIRST_GO_NOTO.Get().GetCoords()
        expectedName = stageDB.GetOcrNameByID(StageType.NOTORIOUS_HUNT, selectedStageID)
        stageLabel = " for stage " + stageDB.GetNameByID(StageType.NOTORIOUS_HUNT, selectedStageID)

        # read first: no scroll or settle wait when the row is visible already
        line = StageListReader.LocateVisibleLine(expectedName, StageListReader.STAGE_LIST_AREA_NOTO)
        if not line:
            index = cls.GetButtonIndex(StageType.NOTORIOUS_HUNT, selectedStageID)
            # Notorious Hunt has no Double Boost banner, so no DoubleBoostOffset() check here
            cls.ScrollStageList(index, 2, False)
            line = StageListReader.LocateStageListLine(expectedName, StageListReader.STAGE_LIST_AREA_NOTO)

        if not cls.ClickStageRow("ClickOnNotoriousHuntStageType", expectedName, line, firstGoButton, stageLabel):
            return

        Logger.Log("<--- ClickOnNotoriousHuntStageType End", LogLevel.DEBUG)

    # Clicks the Go button of the row found at line and confirms the teleport; aborts when line is False.
    # Returns False when testingMode only simulated the click.
    @classmethod
    def ClickStageRow(cls, context, expectedName, line, firstGoButton, logSuffix=""):
        if not line:
            cls.AbortStageSelect(context, "stage_select.abort_row", expectedName)

        # row card height differs by stage type (Area Patrol/Expert rows are taller than Combat
        # Sim category rows), so locate the actual Go button instead of guessing its offset
        goLine = StageListReader.LocateGoButton(firstGoButton[0], line.y)

        if not goLine:
            cls.AbortStageSelect(context, "stage_select.abort_go", expectedName)

        # OCR coordinates are screen-based, Click is client-based
        clickOnStage = [firstGoButton[0], (goLine.y + (goLine.h // 2)) - GetGameClientOrigin()[1]]

        Logger.Log(f"Clicking at y={clickOnStage[1]}{logSuffix}", LogLevel.VERBOSE)
        if Constants.testingMode:
            TestClick(clickOnStage)
            return False
        Click(clickOnStage)

        # If correctly pressed on a GO Button, a tp-confirm should be found
        Confirm.OPTIONS_2.Click(300)
        return True

    # A normalized button index that correctly maps to the GUI button.
    @classmethod
    def GetButtonIndex(cls, selectedTypeID, selectedStageID=0):
        stageDB = StageDatabase.GetInstance()

        Logger.Log("+=+=+ GetButtonIndex +=+=+", LogLevel.DEBUG)
        # Stage Types with normal ascending order
        match selectedTypeID:
            case StageType.BASIC_MATERIAL:
                index = CombatSimIndex.BASIC_MATERIAL
            case StageType.AGENT_PROMOTION:
                index = CombatSimIndex.AGENT_PROMOTION
            case StageType.WENGINE_MODIFICATION:
                index = CombatSimIndex.WENGINE_MODIFICATION
            case StageType.AGENT_SKILL:
                index = CombatSimIndex.AGENT_SKILL
            # Stage Types with burnout-first then desc ordering -- walk the list to get real position
            case StageType.AREA_PATROL | StageType.NOTORIOUS_HUNT | StageType.EXPERT_CHALLENGE:
                index = stageDB.GetOrderedIndexByID(selectedTypeID, selectedStageID)
            case _:
                index = selectedStageID
        return index

    # Backs out to the game, alerts the user, and raises. A locate miss means we don't
    # actually know where the target is, so this replaces guessing with a computed offset.
    # The log and the exception stay in English; only the alert is localized.
    @classmethod
    def AbortStageSelect(cls, context, messageKey, name):
        message = Lang_en.STRINGS[messageKey].replace("{name}", name)
        Logger.Log(message, LogLevel.ERROR)
        try:
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
        except ScreenNavError as navErr:
            GlobalReport.AddError(navErr)
        # nobody is there to close it; the exception reaches the report
        if not RemoteRuns.IsUnattended():
            alertText = Locale.Get(messageKey).replace("{name}", name)
            GuiBridge.Alert(alertText + "\n" + Locale.Get("stage_select.abort_blind"),
                            Locale.Get("stage_select.abort_title"))
        raise RuntimeError(context + ": " + message)

    @classmethod
    def ExpectedRowName(cls, selectedTypeID, selectedStageID):
        if selectedTypeID in (StageType.BASIC_MATERIAL, StageType.AGENT_PROMOTION,
                                StageType.WENGINE_MODIFICATION, StageType.AGENT_SKILL):
            return StageTypeDatabase.GetInstance().GetNameByID(selectedTypeID)
        return StageDatabase.GetInstance().GetOcrNameByID(selectedTypeID, selectedStageID)

    @classmethod
    def ScrollStageList(cls, stageID, buttonsOnPage, doubleBoost=False):
        Logger.Log("+=+=+ ScrollStageList +=+=+", LogLevel.VERBOSE)
        # scrolls until button to be pressed on is clickable
        scrolls = stageID - buttonsOnPage

        Logger.Log(f"Scrolling {scrolls} times", LogLevel.VERBOSE)
        if scrolls <= 0:
            return
        MouseWheel("WheelDown", scrolls)

        # flat tail after the last step: the wheel's scroll animation eases out
        # over a roughly constant duration regardless of how far it scrolled
        sleepDuration = 500 if doubleBoost else 350
        Logger.Log(f"Waiting for {sleepDuration / 1000} seconds", LogLevel.VERBOSE)

        Sleep(sleepDuration)

    # ==============================================
    # Functions for Double events or Espresso coffee
    # ==============================================

    @classmethod
    def DoubleBoostOffset(cls):
        Logger.Log("+=+=+ DoubleBoostOffset +=+=+", LogLevel.DEBUG)
        if cls.DOUBLE_BOOST_Y.Wait(100, 10, LoggerModule.LOG_WAIT) or cls.DOUBLE_BOOST_N.Wait(100, 10, LoggerModule.LOG_WAIT):
            Logger.Log("DOUBLE BOOST FOUND", LogLevel.VERBOSE)
            return Offset.DOUBLE_BOOST.Get()
        return 0
