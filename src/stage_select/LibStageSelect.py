from automaton_commons.LibCommon import Click, ClickWhile, GridCell, MouseWheel
from automaton_commons.screen.LibOCR import LibOCR
from automaton_commons.screen.LibScreen import GetGameCenter, GetGameClientOrigin, IsUltrawide
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import MouseMove, Sleep, TickCount
from zzz_automaton import Constants
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.ui_navigation.compendium_tabs.CompendiumStageSelect import CompendiumStageSelect
from zzz_automaton.ui_navigation.Navigation import Back, Confirm

# =========================
# UI Helpers
# =========================

# StageSelect is imported inside the methods: stageSelect.py subclasses this class (AHK #Include cycle).
class LibStageSelect:

    @classmethod
    def IsInMaintenanceWarningScreen(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("+=+=+ IsInMaintenanceWarningScreen +=+=+", LogLevel.DEBUG)
        if StageSelect.MAINTENANCE_ACCEPT.Wait(1000):
            Click(StageSelect.MAINTENANCE_ACCEPT)
            Sleep(300)

    @classmethod
    def ClickOnNextHIA(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("ClickOnNextHIA", LogLevel.DEBUG)
        # Click on "next" after loading in
        cls.RequireHIACombatSimStageScreen()
        Sleep(750)
        ClickWhile(StageSelect.BOTTOM_RIGHT_CONFIRM, Back.NORMAL, 200, clickDelay=200)

    @classmethod
    def ClickOnNoReward(cls):
        Logger.Log("ClickOnNoReward", LogLevel.DEBUG)
        Confirm.OPTIONS_2.Click(300)

    @classmethod
    def ToggleBurnout(cls, battery):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("ToggleBurnout", LogLevel.DEBUG)
        cls.RequireHIACombatSimStageScreen()
        Sleep(500)
        Logger.Log(f"battery: {battery} - battery type: {type(battery).__name__}", LogLevel.DEBUG)
        if battery == 80:
            if not StageSelect.Toggle.BURNOUT.Wait(500):
                Logger.Log("Enabling Burnout Mode!", LogLevel.DEBUG)
                Click(StageSelect.Toggle.BURNOUT)
        else:
            if StageSelect.Toggle.BURNOUT.Wait(500):
                Logger.Log("Disabling Burnout Mode!", LogLevel.DEBUG)
                Click(StageSelect.Toggle.BURNOUT)
                Confirm.OPTIONS_2.Click(300)

    @classmethod
    def EnablePursuitOfTheDepths(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("EnablePursuitOfTheDepths", LogLevel.DEBUG)
        cls.RequireHIACombatSimStageScreen()
        Sleep(500)
        if StageSelect.Toggle.PURSUIT.Wait(500):
            Logger.Log("Enabling Pursuit Of The Depths!", LogLevel.DEBUG)
            Click(StageSelect.Toggle.PURSUIT)
            Confirm.OPTIONS_2.Click(300)

    @classmethod
    def EnableRandomEnemy(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("EnableRandomEnemy", LogLevel.DEBUG)
        cls.RequireHIACombatSimStageScreen(20000)
        if not StageSelect.Toggle.RANDOM_ENEMY.Wait(500):
            Logger.Log("Enabling Random Enemy!", LogLevel.DEBUG)
            Click(StageSelect.Toggle.RANDOM_ENEMY)
            Sleep(500)
            return
        Logger.Log("Random Enemy already enabled!", LogLevel.DEBUG)

    # any Screen you see where you can select a stage in HIA-CombatSim
    @classmethod
    def RequireHIACombatSimStageScreen(cls, delay=10000):
        Logger.Log(" ---> RequireHIACombatSimStageScreen", LogLevel.DEBUG)
        # check for a reward popup after spending battery
        deadline = TickCount() + delay
        while (not Back.NORMAL.Wait(100)) and (TickCount() < deadline):
            Confirm.OPTIONS_2.Click(50)
        Back.NORMAL.WaitError(50)
        Logger.Log("-> IsInHIACombatSimStageScreen is true", LogLevel.VERBOSE)
        Logger.Log(" <--- RequireHIACombatSimStageScreen", LogLevel.DEBUG)

    @classmethod
    def SelectTeamPreset(cls, preset):
        # A 16:9 screen shows max 6 presets at a time; a 21:9 screen shows 9.
        Logger.Log("----> SelectPreset Start", LogLevel.DEBUG)
        tileW = Offset.PRESET_COLUMN.Get()
        tileH = Offset.PRESET_ROW.Get()
        startX = Offset.PRESET_X_START_POSITION.Get()
        startY = Offset.PRESET_Y_START_POSITION.GetY()

        totalRows = 3
        if IsUltrawide():
            totalColumns, maxPresets = 3, 21
        else:
            totalColumns, maxPresets = 2, 20

        Logger.Log(f"startX: {startX}, startY: {startY}, totalColumns: {totalColumns}", LogLevel.VERBOSE)

        # There are max 21 presets
        if (preset < 1) or (preset > maxPresets):
            Logger.Log(f"Invalid preset index: {preset}", LogLevel.ERROR)
            return False

        preset0 = preset - 1
        absoluteRow = preset0 // totalColumns
        scrolls = max(0, absoluteRow - (totalRows - 1))
        row = min(absoluteRow, totalRows - 1)
        col = preset0 % totalColumns
        Logger.Log(f"preset={preset}, scrolls={scrolls}, row={row}, col={col}", LogLevel.VERBOSE)

        baseSleep = 550
        extraSleep = ((scrolls - 2) * 100) if (scrolls >= 3) else 0
        if scrolls > 0:
            MouseMove(GetGameCenter()[0], GetGameCenter()[1], 0)
            Sleep(500)
            MouseWheel("WheelDown", scrolls)
            Sleep(baseSleep + extraSleep)

        tileX = startX + (tileW * col)
        tileY = startY + (tileH * row)
        Click([tileX, tileY])

        Logger.Log(f"Preset {preset} selected.", LogLevel.DEBUG)
        Logger.Log("<---- SelectPreset End", LogLevel.DEBUG)
        return True

    # ============================================
    # Navigate through the horizontal menu (Stage)
    # ============================================

    # Moves through the individual stages of Combat Simulation
    @classmethod
    def NavCombatSimulationStage(cls, selectedTypeID, selectedStageID):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("---> NavCombatSimulationStage Start", LogLevel.DEBUG)

        # check if in the correct screen
        cls.RequireHIACombatSimStageScreen()
        Sleep(500)

        firstStage = StageSelect.Card.FIRST_STAGE.Get().GetCoords()
        total = StageDatabase.GetInstance().CountByTypeID(selectedTypeID)

        # hover the carousel so the wheel targets it
        MouseMove(firstStage[0], firstStage[1], 0)
        Sleep(200)
        cls.ScrollToStage(selectedStageID, total)

        expectedName = StageDatabase.GetInstance().GetOcrNameByID(selectedTypeID, selectedStageID)
        line = cls.LocateCardLine(expectedName)

        if not line:
            CompendiumStageSelect.AbortStageSelect("NavCombatSimulationStage", "stage_select.abort_card", expectedName)

        # OCR coordinates are screen-based, Click is client-based
        clickOnStage = [(line.x + (line.w // 2)) - GetGameClientOrigin()[0], firstStage[1]]
        Click(clickOnStage)

        Logger.Log("<--- NavCombatSimulationStage End", LogLevel.DEBUG)

    # OCRs the whole card row in one pass and returns the matched line's absolute {x,y,w,h},
    # nudging the scroll and retrying if the target isn't visible yet.
    @classmethod
    def LocateCardLine(cls, expectedName):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        origin = GetGameClientOrigin()
        box = StageSelect.CombatSim.CARD_LIST_AREA.Get()
        topLeft = box.GetTopLeftCoords()
        bottomRight = box.GetBottomRightCoords()
        x = origin[0] + topLeft[0]
        y = origin[1] + topLeft[1]
        w = bottomRight[0] - topLeft[0]
        h = bottomRight[1] - topLeft[1]

        if Constants.testingMode:
            pass  # LibOCR.highlight(x, y, w, h, 600)

        Logger.Log("Locating '" + expectedName + "' in the stage carousel", LogLevel.DEBUG)
        line = LibOCR.RetryLocateCardBlock(x, y, w, h, expectedName, 3)
        if line:
            return line

        for _ in range(2):
            Logger.Log("Still no match; nudging scroll once more.", LogLevel.DEBUG)
            MouseWheel("WheelDown", 1)
            Sleep(600)
            line = LibOCR.RetryLocateCardBlock(x, y, w, h, expectedName, 2)
            if line:
                return line
        return False

    @classmethod
    def CountSelectedCards(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("+=+=+ CountSelectedCards +=+=+", LogLevel.DEBUG)

        # Some small delay to allow the cards to finish their animation before scanning
        Sleep(300)

        selectedCards = 0

        # checks how many cards are selected
        for index in range(1, StageSelect.Card.MAX_AMOUNT + 1):
            checkSpot = GridCell(StageSelect.Card.NOT_SELECTED.Get(), index, 1, Offset.CARDS.Get(), 0)
            checkSpot.SetName("Card" + str(index))

            if not checkSpot.Wait(50):
                selectedCards += 1
            else:
                break
        return selectedCards

    # ============================================
    # Find StageType TP Functions
    # ============================================

    @classmethod
    def ScrollToStage(cls, stageID, total):
        visible = 5
        maxScroll = max(0, total - visible)
        targetScroll = max(0, stageID - visible)
        Logger.Log(f"Scrolling to stage {stageID} of {total}, maxScroll={maxScroll}, targetScroll={targetScroll}", LogLevel.DEBUG)

        # Reset to the top first (safe no-op if already there) -- the carousel
        # remembers its scroll position from the last visit, so we can't assume
        # a starting point -- then scroll down to the exact target.
        MouseWheel("WheelUp", maxScroll)
        Sleep(500)

        if targetScroll > 0:
            MouseWheel("WheelDown", targetScroll)
            Sleep(500)
        return stageID - 1 - targetScroll

    # ============================================
    # Sort Functions
    # ============================================

    @staticmethod
    def SortBatteryRuns(selectedBatteryRuns):
        result = []
        groups = {}  # store value -> index in result

        for val in selectedBatteryRuns:
            if val not in groups:
                # create a new sub-list for this val
                result.append([val])
                groups[val] = len(result) - 1  # remember which slot
            else:
                # append to existing sub-list
                result[groups[val]].append(val)
        return result
