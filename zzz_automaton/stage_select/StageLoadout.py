from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, ClickUntil, ClickWhile, GridCell
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import GetGameClientOrigin
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep, TickCount
from zzz_automaton.i18n.GameNames import GameNames
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.stage_select.LibStageSelect import LibStageSelect

# =======================================
# Combat Simulation cards and team preset: what must be set before deploying
# =======================================

# StageSelect is imported inside the methods: stageSelect.py subclasses this class (AHK #Include cycle).
class StageLoadout(LibStageSelect):

    @classmethod
    def SelectCards(cls, neededCardAmount):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("--> SelectCards Start", LogLevel.DEBUG)

        # 1, Count how many cards are currently selected
        selectedCardAmount = cls.CountSelectedCards()

        # 2. Math how many cards will change (value positive: add, value negative: remove)
        changeCardsBy = neededCardAmount - selectedCardAmount
        Logger.Log(f"Card will be changed by: {changeCardsBy}", LogLevel.VERBOSE)

        # 3. if needed -> first enters card changing screen and adds/removes the calculated amount
        if changeCardsBy != 0:
            ClickUntil(StageSelect.Card.CHANGE, StageSelect.Card.SCREEN, 200)
            for _ in range(abs(changeCardsBy)):
                if changeCardsBy > 0:
                    Click(StageSelect.Card.ADD, 250)
                else:
                    Click(StageSelect.Card.REMOVE, 250)
            Logger.Log("Card were changed.", LogLevel.VERBOSE)
            # then leaves card changing screen
            ClickUntil(StageSelect.BOTTOM_RIGHT_CONFIRM, StageSelect.CombatSim.STAGE_SCREEN, 2000, timeout=6000)

            Sleep(250)
            # 4. Check again to make sure Cards were properly adjusted
            selectedCardAmount = cls.CountSelectedCards()

        if selectedCardAmount != neededCardAmount:
            raise RuntimeError(f"Error: after changing cards, selectedCards is {selectedCardAmount} but should be {neededCardAmount}")
        else:
            Logger.Log(f"Successfully changed cards to {selectedCardAmount}", LogLevel.INFO)

        Logger.Log("<-- SelectCards End", LogLevel.DEBUG)

    # Selects maximum possible cards to enable a run
    # Used in situations where the remaining battery to be spent is unclear
    # - in PRESET, after all possible 100 battery per run clears are done
    @classmethod
    def SelectMaxCards(cls):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("--> SelectCardsEX Start", LogLevel.DEBUG)

        if StageSelect.Card.INVALID.Wait(50, 10, LoggerModule.LOG_WAIT):
            # enter card changing screen
            ClickUntil(StageSelect.Card.CHANGE, StageSelect.Card.SCREEN, 200)
            Sleep(500)
            Logger.Log("Decreasing cards until a run becomes possible.", LogLevel.VERBOSE)
            ClickWhile(StageSelect.Card.REMOVE, StageSelect.Card.INVALID, 50, 10, settleMs=250)
            # then leaves card changing screen
            ClickUntil(StageSelect.BOTTOM_RIGHT_CONFIRM, StageSelect.CombatSim.STAGE_SCREEN, 2000, timeout=6000)
        selectedCardAmount = cls.CountSelectedCards()
        Logger.Log(f"Selected cards: {selectedCardAmount}", LogLevel.DEBUG)
        Logger.Log("<-- SelectCardsEX End", LogLevel.DEBUG)
        return selectedCardAmount

    @classmethod
    def SelectTeam(cls, preset, useOCR=True):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("--> SelectTeam Start", LogLevel.DEBUG)
        if useOCR:
            isExpectedTeam = cls.IsExpectedTeam(preset.GetCharOrder())
            # If the expected team is already selected, exit early
            if isExpectedTeam:
                Logger.Log("<-- SelectTeam End", LogLevel.DEBUG)
                return
        position = preset.GetPresetPosition()
        if position is None:
            raise RuntimeError(Locale.Get("team_preset.missing"))
        # only click to change team if the expected team isn't selected
        StageSelect.Preset.Config().WaitError(5000)
        ClickUntil(StageSelect.Preset.Config(), StageSelect.Preset.Deploy(), 500)
        Sleep(500)  # Wait until list can be scrolled
        cls.SelectTeamPreset(position)
        ClickUntil(StageSelect.Preset.Deploy(), StageSelect.Preset.Config(), 500)

        Logger.Log("<-- SelectTeam End", LogLevel.DEBUG)

    @classmethod
    def DeployTeam(cls, costsBattery: bool = True):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("--> DeployTeam Start", LogLevel.DEBUG)
        # Finally we click on "Deploy"
        StageSelect.Preset.Config().WaitError(5000)
        if costsBattery:
            DryRun.End("deploy the team into a fight that costs battery", StageSelect.BOTTOM_RIGHT_CONFIRM)
        Click(StageSelect.BOTTOM_RIGHT_CONFIRM)
        Logger.Log("<-- DeployTeam End", LogLevel.DEBUG)

    @classmethod
    def IsExpectedTeam(cls, characters):
        from zzz_automaton.stage_select.StageSelect import StageSelect
        Logger.Log("--> ReadCharacterNames Start", LogLevel.DEBUG)
        # We read the character names for the report
        cardOffset = Offset.TEAM_CARD_OFFSET.Get()
        w = Offset.TEAM_CARD_W.Get()
        h = Offset.TEAM_CARD_H.Get()

        pos = StageSelect.Preset.FIRST_CARD_NAME.GetCoords()
        origin = GetGameClientOrigin()
        startTime = TickCount()
        arr = []

        for index, character in enumerate(characters, start=1):
            cell = GridCell([origin[0] + pos[0], origin[1] + pos[1]], index, 1, cardOffset, 0)
            x, y = cell[0], cell[1]

            ocrText = LibOCR.ReadText(x, y, w, h)
            Logger.Log("-- Character from input: " + character.name, LogLevel.VERBOSE)

            if LibOCR.NameMatches(ocrText, GameNames.Agent(character.id, character.name)):
                Logger.Log("-- Matched: " + character.name, LogLevel.DEBUG)
                arr.append(True)
        Logger.Log(f"-- Time taken to OCR: {TickCount() - startTime}ms", LogLevel.VERBOSE)
        Logger.Log("<-- ReadCharacterNames End", LogLevel.DEBUG)
        Logger.Log("-- Character name detection success: " + ("YES" if len(arr) == len(characters) else "NO"), LogLevel.INFO)
        return len(arr) == len(characters)
