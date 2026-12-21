import traceback
from types import SimpleNamespace

from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import AddOffset, Click, GetColor, GridCell, SendKey
from automaton_commons.remote.Uninterruptible import Uninterruptible
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameClientOrigin,
    GetGameClientSize,
    Position,
    Resolution,
)
from automaton_commons.screen.navigation.ScreenNav import IsInScreen, OpenByKey, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep, TickCount
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.stage_select.LibStageSelect import LibStageSelect
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key


class Outposts:
    # Commission enemies come from these stage lists, checked in this order
    ENEMY_TYPES = (StageType.NOTORIOUS_HUNT, StageType.EXPERT_CHALLENGE)

    INTEL_BOARD = PixelDef("", Position.R, AspectRatio.U, "Outposts.INTEL_BOARD", {
        Resolution.FHD: [2115, 50, Offset.NONE], Resolution.WUXGA: [2115, 110, Offset.NONE],
        Resolution.QHD: [2785, 75, Offset.NONE], Resolution.WQXGA: [2785, 155, Offset.NONE]
    })
    INTEL_BOARD_TIMEOUT_MS = 15000

    class State:
        COMMISSIONS_AVAILABLE = True
        WEEKLY_CAPPED = False
        NH_FILTER = None
        HC_FILTER = None
        EC_FILTER = None

    class Filter:
        class States:
            ALL = {
                "ENABLED":     {"color": "0x008BFF", "text": "Enabled"},
                "DISABLED":    {"color": "0x1C1C1C", "text": "Disabled"},
                "UNAVAILABLE": {"color": "0x0B0B0B", "text": "Unavailable"}
            }

            ENABLED = ALL["ENABLED"]
            DISABLED = ALL["DISABLED"]
            UNAVAILABLE = ALL["UNAVAILABLE"]

        OPEN = PixelDef("0x0D8EFE", Position.R, AspectRatio.U, "Filter.OPEN", {
            Resolution.FHD: [1555, 1015, Offset.NONE],
            Resolution.QHD: [2090, 1353, Offset.NONE]
        })
        RESET = PixelDef("0xFF5D00", Position.R, AspectRatio.U, "Filter.RESET", {
            Resolution.FHD: [2094, 1017, Offset.NONE],
            Resolution.QHD: [2814, 1356, Offset.NONE]
        })
        # Hard Commission with MAX_OUTPOST_ROWS rows of joined outposts above it; fewer rows move it up
        LAST_OBJECTIVE = PixelDef("0x1C1C1C", Position.R, AspectRatio.U, "Filter.LAST_OBJECTIVE", {
            Resolution.FHD: [2068,  728, Offset.NONE],
            Resolution.QHD: [2779, 971, Offset.NONE]
        })
        # Left edge of the first joined outpost button, clear of its label
        FIRST_OUTPOST = PixelDef("", Position.R, AspectRatio.U, "Filter.FIRST_OUTPOST", {
            Resolution.FHD: [1952, 323, Offset.NONE],
            Resolution.QHD: [2630, 430, Offset.NONE]
        })
        # Two outposts per row, 10 outposts at most
        MAX_OUTPOST_ROWS = 5

    # set here: a nested class body can't see Filter
    State.NH_FILTER = Filter.States.DISABLED
    State.HC_FILTER = Filter.States.DISABLED
    State.EC_FILTER = Filter.States.DISABLED

    class Buttons:
        POINTS_EX = PixelDef("0x914AFF", Position.R, AspectRatio.U, "Buttons.POINTS_EX", {
            Resolution.FHD: [1624, 1041, Offset.NONE],
            Resolution.QHD: [2182, 1388, Offset.NONE]
        })
        RESET_BOARD = PixelDef("",          Position.R, AspectRatio.U, "Buttons.RESET_BOARD", {
            Resolution.FHD: [1468, 1028, Offset.NONE],
            Resolution.QHD: [1973, 1371, Offset.NONE]
        })

    class Commission:
        # This pixel in reality is centered. For the sake of not using a complex offset, the pixel was moved far to the middle of the card so that the offsets matter less.
        FIRST_COMMISSION = PixelDef("", Position.L, AspectRatio.U, "Commission.FIRST_COMMISSION", {
            Resolution.FHD: [350, 400, Offset.NONE],
            Resolution.QHD: [350, 400, Offset.NONE]
        })
        CLOSE_COMMISSION = PixelDef("0XC01C00", Position.C, AspectRatio.U, "Commission.CLOSE_COMMISSION", {
            Resolution.FHD: [1913, 272, Offset.NONE],
            Resolution.QHD: [2550, 363, Offset.NONE]
        })
        ACCEPT_COMMISSION = PixelDef("", Position.C, AspectRatio.U, "Commission.ACCEPT_COMMISSION", {
            Resolution.FHD: [1370, 850, Offset.NONE],
            Resolution.QHD: [1841, 1133, Offset.NONE]
        })
        REWARDS = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "Commission.REWARDS", {
            Resolution.FHD: [1322, 740, Offset.NONE],
            Resolution.QHD: [1776, 987, Offset.NONE]
        })
        NAME = PixelDef("", Position.C, AspectRatio.U, "Commission.NAME", {
            Resolution.FHD: [ 667, 340, Offset.NONE],
            Resolution.QHD: [896, 453, Offset.NONE]
        })
        # OCR area under NAME, as fractions of the client height (900x50 px at 1440p)
        NAME_OCR_WIDTH_RATIO = 900 / 1440
        NAME_OCR_HEIGHT_RATIO = 50 / 1440
        # Body text of the "Delegated Commission Complete" popup, width and height are fractions of the client height
        CAP_TEXT = PixelDef("", Position.C, AspectRatio.U, "Commission.CAP_TEXT", {
            Resolution.FHD: [168, 521, Offset.NONE],
            Resolution.QHD: [224, 695, Offset.NONE]
        })
        CAP_TEXT_WIDTH_RATIO = 1.45
        CAP_TEXT_HEIGHT_RATIO = 0.056
        CAP_POPUP_WAIT_MS = 800
        ACCEPT_POPUP_WAIT_MS = 400
        EXPIRE_POPUP_WAIT_MS = 800
        EXPIRE_POPUP_OCR_MS = 1200

    @classmethod
    def GetFilterStateByColor(cls, color):
        for state in cls.Filter.States.ALL.values():
            if state["color"] == color:
                return state
        return cls.Filter.States.UNAVAILABLE

    @classmethod
    def IsInIntelBoard(cls, delay=500):
        Logger.Log("+=+=+ IsInIntelBoard +=+=+", LogLevel.DEBUG)
        position = cls.Buttons.POINTS_EX
        posFound = position.Wait(delay, 0, LoggerModule.LOG_WAIT)
        if posFound:
            cls.State.COMMISSIONS_AVAILABLE = True
            return posFound
        else:
            offsettedPosition = AddOffset(position.Get(), Offset.NO_COMMISSIONS_OFFSET.Get(), 0)
            posFound = offsettedPosition.Wait(delay, 0, LoggerModule.LOG_WAIT)
            if posFound:
                cls.State.COMMISSIONS_AVAILABLE = False
                return posFound
        return None

    @classmethod
    def BackToIntelBoard(cls, loops=10, delay=500):
        Logger.Log("+=+=+ BackToIntelBoard +=+=+", LogLevel.DEBUG)
        if cls.IsInIntelBoard(50):
            return
        for _ in range(loops):
            SendKey("Esc")
            Sleep(400)
            if cls.IsInIntelBoard(delay):
                break

    @classmethod
    def OpenIntelBoard(cls):
        Logger.Log("+=+=+ ClickOnIntelBoard +=+=+", LogLevel.DEBUG)
        if cls.IsInIntelBoard():
            Logger.Log("Already in Intel Board", LogLevel.DEBUG)
            return
        Logger.Log("Opening Intel Board", LogLevel.DEBUG)
        OpenByKey(Key.InterKnot, Back.NORMAL, Game.PHONE_CIRCLE, 3000, 50, 250)
        Click(cls.INTEL_BOARD, 300)
        Sleep(500)

    # ==============================================
    # Intel Board Filter functions
    # ==============================================

    @classmethod
    def OpenIntelBoardFilter(cls):
        Logger.Log("+=+=+ OpenIntelBoardFilter +=+=+", LogLevel.DEBUG)
        if cls.IsInIntelBoard():
            position = cls.Filter.OPEN
            if not cls.State.COMMISSIONS_AVAILABLE:
                position = AddOffset(position.Get(), Offset.NO_COMMISSIONS_OFFSET.Get(), 0)
            Click(position)
            Sleep(600)

    # False when the filter shows no joined outposts: without one the board has no commissions
    @classmethod
    def OpenAndFilterIntelBoard(cls):
        Logger.Log("+=+=+ OpenAndFilterIntelBoard +=+=+", LogLevel.DEBUG)

        nhStatus = cls.State.NH_FILTER is cls.Filter.States.ENABLED
        hcStatus = (cls.State.HC_FILTER is cls.Filter.States.DISABLED) or (cls.State.HC_FILTER is cls.Filter.States.UNAVAILABLE)
        ecStatus = cls.State.EC_FILTER is cls.Filter.States.ENABLED

        # If everything is true that means that we toggled the status of the filters
        # at least once and we know they are in a good state
        if nhStatus and hcStatus and ecStatus:
            return True

        cls.OpenIntelBoardFilter()
        if IsInScreen(cls.Filter.RESET, 1000):
            outpostRows = cls.CountOutpostRows()
            if outpostRows == 0:
                Logger.Log("No outposts joined, there are no commissions to take.", LogLevel.WARN)
                cls.BackToIntelBoard(10, 1000)
                return False
            cls.DisableAllOutpostFilters(outpostRows)
            cls.FilterByCommission(outpostRows)
        cls.BackToIntelBoard(10, 1000)
        return True

    # Rows of joined outposts in the filter panel: the first one past the last row lands on the Objective header
    @classmethod
    def CountOutpostRows(cls):
        x0, y0 = cls.Filter.FIRST_OUTPOST.GetCoords()
        buttonStates = (cls.Filter.States.ENABLED, cls.Filter.States.DISABLED)
        rows = 0
        while rows < cls.Filter.MAX_OUTPOST_ROWS:
            y = y0 + (rows * Offset.FILTER_ROW.Get())
            if cls.GetFilterStateByColor(GetColor(SimpleNamespace(coords=[x0, y]))) not in buttonStates:
                break
            rows += 1
        Logger.Log(f"Found {rows} rows of joined outposts in the filter", LogLevel.DEBUG)
        return rows

    @classmethod
    def FindLastFilterOption(cls, outpostRows):
        Logger.Log("+=+=+ FindLastFilterOption +=+=+", LogLevel.DEBUG)
        missingRows = cls.Filter.MAX_OUTPOST_ROWS - outpostRows
        x0 = cls.Filter.LAST_OBJECTIVE.GetCoords()[0]
        y0 = cls.Filter.LAST_OBJECTIVE.GetCoords()[1] - (missingRows * Offset.FILTER_ROW.Get())

        lastFilter = SimpleNamespace(coords=[x0, y0])
        lfColor = GetColor(lastFilter)

        cls.State.HC_FILTER = cls.GetFilterStateByColor(lfColor)
        Logger.Log(f"Found last filter option at [{x0},{y0}]. Status is: {cls.State.HC_FILTER['text']}", LogLevel.INFO)
        return [x0, y0]

    @classmethod
    def FilterByCommission(cls, outpostRows):
        Logger.Log("+=+=+ FilterByCommission +=+=+", LogLevel.DEBUG)
        lastFilterOption = cls.FindLastFilterOption(outpostRows)

        # HC
        x0 = lastFilterOption[0]
        y0 = lastFilterOption[1]
        if cls.GetFilterStateByColor(GetColor(SimpleNamespace(coords=[x0, y0]))) is cls.Filter.States.ENABLED:
            cls.State.HC_FILTER = cls.Filter.States.DISABLED
            Click([x0, y0], 200)
            Logger.Log(f"Setting HC Filter at [{x0},{y0}] to {cls.State.HC_FILTER['text']}", LogLevel.INFO)

        # EC
        x0 = lastFilterOption[0] + Offset.FILTER_COLUMN.Get()
        y0 = lastFilterOption[1] - Offset.FILTER_ROW.Get()
        if cls.GetFilterStateByColor(GetColor(SimpleNamespace(coords=[x0, y0]))) is cls.Filter.States.DISABLED:
            cls.State.EC_FILTER = cls.Filter.States.ENABLED
            Click([x0, y0], 200)
            Logger.Log(f"Setting EC Filter at [{x0},{y0}] to {cls.State.EC_FILTER['text']}", LogLevel.INFO)

        # NH
        x0 = lastFilterOption[0]
        y0 = lastFilterOption[1] - Offset.FILTER_ROW.Get()
        if cls.GetFilterStateByColor(GetColor(SimpleNamespace(coords=[x0, y0]))) is cls.Filter.States.DISABLED:
            cls.State.NH_FILTER = cls.Filter.States.ENABLED
            Click([x0, y0], 200)
            Logger.Log(f"Setting NH Filter at [{x0},{y0}] to {cls.State.NH_FILTER['text']}", LogLevel.INFO)

    @classmethod
    def DisableAllOutpostFilters(cls, outpostRows):
        Logger.Log("+=+=+ DisableAllOutpostFilters +=+=+", LogLevel.DEBUG)
        lastFilterOption = cls.FindLastFilterOption(outpostRows)
        initialPosition = [lastFilterOption[0], lastFilterOption[1] - Offset.OBJECTIVE_OUTPOST_OFFSET.Get()]
        enabledColor = cls.Filter.States.ENABLED["color"]

        # the filter rows go upwards from the last option
        for row in range(1, outpostRows + 1):
            for col in range(1, 3):
                cell = GridCell(initialPosition, col, row, Offset.FILTER_COLUMN.Get(), -Offset.FILTER_ROW.Get())
                x0, y0 = cell[0], cell[1]
                outpost = SimpleNamespace(coords=[x0, y0])
                outpostColor = GetColor(outpost)
                if outpostColor == enabledColor:
                    Logger.Log(f"Disabling Outpost at [{x0},{y0}] to Disabled", LogLevel.INFO)
                    Click([x0, y0], 25)

    # ==============================================
    # Outpost Farming functions
    # ==============================================

    @classmethod
    def ResetCommissions(cls):
        Logger.Log("+=+=+ ResetCommissions +=+=+", LogLevel.DEBUG)
        position = cls.Buttons.RESET_BOARD
        if not cls.State.COMMISSIONS_AVAILABLE:
            position = AddOffset(position.Get(), Offset.NO_COMMISSIONS_OFFSET.Get(), 0)
        Click(position)
        Sleep(700)

    @classmethod
    def ClickOnFirstCommission(cls):
        Logger.Log("+=+=+ ClickOnFirstCommission +=+=+", LogLevel.DEBUG)
        Click(cls.Commission.FIRST_COMMISSION)
        return bool(cls.Commission.CLOSE_COMMISSION.Wait(300, 0, LoggerModule.LOG_WAIT))

    # Use OCR text from the commission name area and fuzzily match it against known enemy names.
    # This helps tolerate OCR mistakes by comparing normalized strings and picking the nearest candidate.
    @classmethod
    def DetectEnemy(cls):
        stageDB = StageDatabase.GetInstance()

        Logger.Log("+=+=+ DetectEnemy +=+=+", LogLevel.DEBUG)
        startTime = TickCount()

        pos = cls.Commission.NAME.GetCoords()
        size = GetGameClientSize()
        origin = GetGameClientOrigin()
        x, y = origin[0] + pos[0], origin[1] + pos[1]
        w = int((size[1] * cls.Commission.NAME_OCR_WIDTH_RATIO) + 0.5)
        h = int((size[1] * cls.Commission.NAME_OCR_HEIGHT_RATIO) + 0.5)

        ocrText = LibOCR.ReadText(x, y, w, h, [3.0])
        # "Commission is about to expire" pops up on open and blurs the name until dismissed
        if (ocrText == "") and Confirm.DontShowAgain(cls.Commission.EXPIRE_POPUP_OCR_MS):
            ocrText = LibOCR.ReadText(x, y, w, h, [3.0])
        Logger.Log(f"-- Time taken to OCR: {TickCount() - startTime}ms", LogLevel.VERBOSE)
        Logger.Log(f"-- Taking OCR capture at [{pos[0]},{pos[1]}]", LogLevel.DEBUG)

        if ocrText == "":
            Logger.Log("Couldn't read the enemy name", LogLevel.WARN)
            return False

        stage = cls._MatchByOcrName(ocrText)
        if stage:
            Logger.Log(f"-- Time taken to OCR and find a match: {TickCount() - startTime}ms", LogLevel.VERBOSE)
            return stage

        for sType in cls.ENEMY_TYPES:
            match = LibOCR.BestNameMatch(ocrText, stageDB.GetAllNamesByTypeID(sType))
            if match != "":
                Logger.Log(f"-- Time taken to OCR and find a match: {TickCount() - startTime}ms", LogLevel.VERBOSE)
                return stageDB.GetByNameAndType(match, sType)

        Logger.Log("-- No fuzzy enemy match found from OCR text", LogLevel.WARN)
        return False

    # The stage whose ocrName appears in the OCR text, None unless exactly one does.
    # Short words survive OCR typos and renames in the rest of the name better than the full name.
    @classmethod
    def _MatchByOcrName(cls, ocrText: str):
        stageDB = StageDatabase.GetInstance()
        normalizedOCR = LibOCR.NormalizeName(ocrText)

        matches = []
        for sType in cls.ENEMY_TYPES:
            for stageID, stage in stageDB.GetByTypeID(sType).items():
                ocrName = LibOCR.NormalizeName(stageDB.GetOcrNameByID(sType, stageID))
                if (ocrName != "") and (ocrName in normalizedOCR):
                    matches.append(stage)
        if len(matches) != 1:
            return None
        Logger.Log(f"-- ocrName match: {matches[0].name}", LogLevel.DEBUG)
        return matches[0]

    @classmethod
    def AcceptFailed(cls):
        Logger.Log("+=+=+ AcceptFailed +=+=+", LogLevel.DEBUG)
        if not Confirm.DEFAULT.Wait(cls.Commission.ACCEPT_POPUP_WAIT_MS, 0, LoggerModule.LOG_WAIT):
            return False
        # "Commission is about to expire" also has a green Confirm, but the accept went through
        return not Confirm.DontShowAgain(cls.Commission.EXPIRE_POPUP_OCR_MS)

    @classmethod
    def AcceptCommission(cls, stage):
        stageDB = StageDatabase.GetInstance()

        Logger.Log("+=+=+ AcceptCommission +=+=+", LogLevel.DEBUG)
        Logger.Log(str(stageDB.ToString(stage)), LogLevel.DEBUG)

        Click(cls.Commission.ACCEPT_COMMISSION)
        # "Commission is about to expire" pops up after Accept; a Go click outside it would close it unticked
        if Confirm.DEFAULT.Wait(cls.Commission.EXPIRE_POPUP_WAIT_MS, 0, LoggerModule.LOG_WAIT):
            Confirm.DontShowAgain(cls.Commission.EXPIRE_POPUP_OCR_MS)
        Click(cls.Commission.ACCEPT_COMMISSION, 500)  # Go

    class CommissionOutcome:
        NOT_ACCEPTED = "not accepted"
        DRY_RUN = "dry run"
        GAVE_UP = "gave up"
        CLAIMED = "claimed"

    # From Accept to the reward back on the Intel Board: a game killed in between reopens asking to resume the fight.
    @classmethod
    def TakeCommission(cls, stage, number):
        if DryRun.Skip(f"accept and fight commission {number}", cls.Commission.ACCEPT_COMMISSION):
            return cls.CommissionOutcome.DRY_RUN
        with Uninterruptible(f"Outpost commission {number}"):
            cls.AcceptCommission(stage)
            if cls.AcceptFailed():
                return cls.CommissionOutcome.NOT_ACCEPTED
            Logger.Log("Found a suitable commission!", LogLevel.INFO)
            Sleep(650)
            if cls.DoCommission(stage):
                return cls.CommissionOutcome.GAVE_UP
            cls.ClaimCommissionReward()
            return cls.CommissionOutcome.CLAIMED

    # True when the team gave up after dying (the battles return 2 then)
    @classmethod
    def DoCommission(cls, stage):
        from zzz_automaton.stage_select.StageSelect import StageSelect  # lazy: its class body reads the screen ratio
        Logger.Log("+=+=+ DoCommission +=+=+", LogLevel.DEBUG)
        preset = BattleMaster.LoadPreset(BattleMaster.PRESET)

        try:
            LibStageSelect.ClickOnNextHIA()
            LibStageSelect.IsInMaintenanceWarningScreen()

            StageSelect.SelectTeam(preset)
            StageSelect.DeployTeam()
            Confirm.DontShowAgain()  # "Delegated Commission in Progress"
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            cls.BackToIntelBoard(10, 1000)
            return False

        # a give-up ends the outposts (MacroSuites.OutpostMacro)
        if stage.type.id == StageType.NOTORIOUS_HUNT:
            Logger.Log("Starting OUTPOST Notorious Hunt battle!", LogLevel.INFO)
            result = NotoriousHunt.DoNotoriousHunt(stage.id, 1, stopsRun=True)
        elif stage.type.id == StageType.EXPERT_CHALLENGE:
            Logger.Log("Starting OUTPOST Expert Challenge battle!", LogLevel.INFO)
            result = Battle.DoFarming(stage.type.id, 1, stopsRun=True)
        else:
            Logger.Log("Starting OUTPOST Unknown enemy battle!", LogLevel.INFO)
            result = NotoriousHunt.DoNotoriousHunt(99, 1, stopsRun=True)
        return result == 2

    @classmethod
    def CreateDefaultStage(cls):
        stageDB = StageDatabase.GetInstance()

        Logger.Log("+=+=+ CreateDefaultStage +=+=+", LogLevel.DEBUG)
        return stageDB.GetNotFound()

    # The popup that appears once the 1000 weekly points are reached. Sets State.WEEKLY_CAPPED.
    @classmethod
    def ReadWeeklyCap(cls):
        Logger.Log("+=+=+ ReadWeeklyCap +=+=+", LogLevel.DEBUG)
        size = GetGameClientSize()
        origin = GetGameClientOrigin()
        pos = cls.Commission.CAP_TEXT.GetCoords()
        w = int((size[1] * cls.Commission.CAP_TEXT_WIDTH_RATIO) + 0.5)
        h = int((size[1] * cls.Commission.CAP_TEXT_HEIGHT_RATIO) + 0.5)

        normalized = LibOCR.NormalizeName(LibOCR.ReadText(origin[0] + pos[0], origin[1] + pos[1], w, h))
        capped = (LibOCR.NormalizeName(Locale.Get("ocr.outpost_cap_limit")) in normalized) \
            or (LibOCR.NormalizeName(Locale.Get("ocr.outpost_cap_weekly")) in normalized)
        if capped:
            Logger.Log("Weekly acquisition limit popup detected.", LogLevel.INFO)
            cls.State.WEEKLY_CAPPED = True
        return capped

    @classmethod
    def DismissWeeklyCapPopup(cls):
        if not Confirm.DEFAULT.Wait(cls.Commission.CAP_POPUP_WAIT_MS, 0, LoggerModule.LOG_WAIT):
            return False
        if cls.ReadWeeklyCap():
            SendKey("Esc")
            Sleep(500)
            return True
        return False

    # Called once the result screen is gone: the loop below waits through the loading screen for either outcome
    @classmethod
    def ClaimCommissionReward(cls):
        timeout = 30000
        start = TickCount()

        while (TickCount() - start) < timeout:
            if Confirm.DEFAULT.Wait(1000, 0, LoggerModule.LOG_WAIT):
                if cls.ReadWeeklyCap():
                    SendKey("Esc")
                    Sleep(500)
                else:
                    Click(cls.Commission.REWARDS, 500)
                break
            if IsInScreen(Game.PHONE_CIRCLE, 1000):
                OpenByKey(Key.InterKnot, Back.NORMAL, Game.PHONE_CIRCLE, 3000, 50, 250)
                cls.ClickIntoIntelBoard()
                break

    @classmethod
    def ClickIntoIntelBoard(cls):
        start = TickCount()
        while not cls.IsInIntelBoard():
            if (TickCount() - start) >= cls.INTEL_BOARD_TIMEOUT_MS:
                raise ScreenNavError("Couldn't get into the Intel Board")
            Click(cls.INTEL_BOARD, 500)
