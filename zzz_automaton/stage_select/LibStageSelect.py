from automaton_commons.LibCommon import Click, ClickWhile, GridCell, MouseWheel
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import GetGameCenter, GetGameClientOrigin, IsUltrawide
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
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
    NEXT_RETRY_MS = 1500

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
        # Click on "next" after loading in; ClickWhile keeps clicking until the screen changes, so no settle wait first
        cls.RequireHIACombatSimStageScreen()
        # a second click while the restore dialog is still opening closes it again
        ClickWhile(StageSelect.BOTTOM_RIGHT_CONFIRM, Back.NORMAL, 200, clickDelay=200, retryMs=cls.NEXT_RETRY_MS)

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
        totalColumns = 3 if IsUltrawide() else 2
        maxPresets = 20

        Logger.Log(f"startX: {startX}, startY: {startY}, totalColumns: {totalColumns}", LogLevel.VERBOSE)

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
            MouseMove(GetGameCenter()[0], GetGameCenter()[1])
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

        firstStage = StageSelect.Card.FIRST_STAGE.Get().GetCoords()
        expectedName = StageDatabase.GetInstance().GetOcrNameByID(selectedTypeID, selectedStageID)

        # hover the carousel so the wheel targets it
        MouseMove(firstStage[0], firstStage[1])
        line = cls.FindCard(selectedTypeID, selectedStageID, expectedName)

        if not line:
            CompendiumStageSelect.AbortStageSelect("NavCombatSimulationStage", "stage_select.abort_card", expectedName)

        # OCR coordinates are screen-based, Click is client-based
        clickOnStage = [(line.x + (line.w // 2)) - GetGameClientOrigin()[0], firstStage[1]]
        Click(clickOnStage)

        Logger.Log("<--- NavCombatSimulationStage End", LogLevel.DEBUG)

    # Reads the carousel first and scrolls only as far as the cards on screen say, in the right direction;
    # falls back to the blind reset-from-the-start scroll when no card on screen is recognised.
    @classmethod
    def FindCard(cls, typeID, stageID, expectedName):
        Logger.Log("Locating '" + expectedName + "' in the stage carousel", LogLevel.DEBUG)
        blocks = cls.ReadCards()
        line = LibOCR.MatchCardBlock(blocks, expectedName)
        if line:
            Logger.Log(f"Already on screen at [{line.x}, {line.y}]", LogLevel.VERBOSE)
            return line

        notches = cls.NotchesToCard(blocks, typeID, stageID)
        if notches is None:
            Logger.Log("No card recognised; scrolling from the start", LogLevel.DEBUG)
            cls.ScrollToStage(stageID, StageDatabase.GetInstance().CountByTypeID(typeID))
            return cls.LocateCardLine(expectedName, "WheelDown")

        wheel = "WheelUp" if (notches < 0) else "WheelDown"
        if notches != 0:
            Logger.Log(f"Scrolling {wheel} {abs(notches)} to reach it", LogLevel.VERBOSE)
            MouseWheel(wheel, abs(notches))
        line = LibOCR.MatchCardBlock(cls.ReadCards(), expectedName)
        if line:
            Logger.Log(f"Matched at [{line.x}, {line.y}]", LogLevel.VERBOSE)
            return line
        return cls.LocateCardLine(expectedName, wheel)

    # Notches from the cards on screen to stageID: negative scrolls up (towards stage 1), None when no card is known.
    # A card cut off at the edge doesn't read as its name, so it counts as off screen.
    @classmethod
    def NotchesToCard(cls, blocks, typeID, stageID):
        stageDB = StageDatabase.GetInstance()
        ocrNames = {}
        for candidate in range(1, stageDB.CountByTypeID(typeID) + 1):
            ocrNames[candidate] = LibOCR.NormalizeName(stageDB.GetOcrNameByID(typeID, candidate))

        visible = []
        for normalizedText, _ in blocks:
            matches = [candidate for candidate, name in ocrNames.items() if name in normalizedText]
            if len(matches) == 1:
                visible.append(matches[0])
        if not visible:
            return None
        if stageID < min(visible):
            return stageID - min(visible)
        if stageID > max(visible):
            return stageID - max(visible)
        return 0

    @classmethod
    def ReadCards(cls):
        x, y, w, h = cls.CardListRect()
        return LibOCR.ReadCardBlocks(x, y, w, h)

    # The card row in screen coordinates, the space OCR works in
    @classmethod
    def CardListRect(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        origin = GetGameClientOrigin()
        box = StageSelect.CombatSim.CARD_LIST_AREA.Get()
        topLeft = box.GetTopLeftCoords()
        bottomRight = box.GetBottomRightCoords()
        return (origin[0] + topLeft[0]), (origin[1] + topLeft[1]), (bottomRight[0] - topLeft[0]), (bottomRight[1] - topLeft[1])

    # OCRs the whole card row in one pass and returns the matched line's absolute {x,y,w,h},
    # nudging the scroll towards the target and retrying if it isn't visible yet.
    @classmethod
    def LocateCardLine(cls, expectedName, nudge):
        x, y, w, h = cls.CardListRect()

        if Constants.testingMode:
            pass  # LibOCR.highlight(x, y, w, h, 600)

        line = LibOCR.RetryLocateCardBlock(x, y, w, h, expectedName, 3)
        if line:
            return line

        for _ in range(2):
            Logger.Log("Still no match; nudging scroll once more.", LogLevel.DEBUG)
            MouseWheel(nudge, 1)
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
        Logger.Log(f"Scrolling to stage {stageID} of {total}, maxScroll={maxScroll}, targetScroll={targetScroll}", LogLevel.VERBOSE)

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
