from automaton_commons.LibCommon import Click, GridCell, MouseWheel, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.screen.navigation.ScreenNav import OpenByKey
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from yorha import Sleep
from zzz_automaton.Constants import TrainingOptions
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.config.GameIni import GameIni
from zzz_automaton.utils.hotkeys.Key import Key


# The Training Target switch of the Compendium Training tab
class TrainingTarget:
    NOT_SELECTED = PixelDef("0xAAAAAA", Position.C, AspectRatio.U, "TrainingTarget.NOT_SELECTED", {
        Resolution.FHD: [593, 403, 749, 423,  Offset.NONE],
        Resolution.QHD: [676, 538, 1007, 558, Offset.NONE]
    })
    SWITCH = PixelDef("",         Position.C, AspectRatio.U, "TrainingTarget.SWITCH", {
        Resolution.FHD: [1689, 356, Offset.NONE],
        Resolution.QHD: [2270, 475, Offset.NONE]
    })
    CLEAR = PixelDef("0x1B70DE", Position.C, AspectRatio.U, "TrainingTarget.CLEAR", {
        Resolution.FHD: [1324,  818, Offset.NONE],
        Resolution.QHD: [1779, 1091, Offset.NONE]
    })
    FIRST_TARGET = PixelDef("",         Position.C, AspectRatio.U, "TrainingTarget.FIRST_TARGET", {
        Resolution.FHD: [ 820, 470, Offset.NONE],
        Resolution.QHD: [1102, 627, Offset.NONE]
    })
    RESELECT = False

    @classmethod
    def Toggle(cls, enable=False):
        Logger.Log("+=+=+ ToggleTrainingTarget +=+=+", LogLevel.DEBUG)

        if enable:
            # Reenables the training target. Logically used post combat.
            col = GameIni.ValidateTrainingTarget(AccountSettings.Read("trainingTarget_column", 0), 6)
            row = GameIni.ValidateTrainingTarget(AccountSettings.Read("trainingTarget_row", 0))
            if (col == 0) or (row == 0) or (not cls.RESELECT):
                Logger.Log("No Target will be selected.", LogLevel.DEBUG)
                return

            Logger.Log(f"Selected TrainingTarget: {row} | {col}", LogLevel.DEBUG)
            # 1. Disabling and opening the screen to switch training target
            cls.Disable()
            Click(cls.SWITCH, 300)
            MouseMove(GetGameCenter()[0], GetGameCenter()[1])
            cls.CLEAR.Wait(1000, 0, LoggerModule.LOG_WAIT)

            # 2. Scrolling until the target is visibly clickable
            rowsDisplayed = 2
            scrolls = max(row - rowsDisplayed, 0)
            Logger.Log(f"Scrolling {scrolls} times.", LogLevel.VERBOSE)
            Sleep(500)
            MouseWheel("WheelDown", scrolls)
            Sleep(500)

            # 3. Clicking and confirming the target
            # after the scroll any row past the first sits on the second visible one
            visibleRow = min(row, 2)
            target = GridCell(cls.FIRST_TARGET.Get(), col, visibleRow, Offset.TRAINING_TARGET_X.Get(), Offset.TRAINING_TARGET_Y.Get())
            Click(target, 300)
            Click(cls.CLEAR, 300)
            Confirm.OPTIONS_2.Click(300)
            Sleep(500)

        else:
            # Disables the training target to reset the order of stages to the default.
            cls.Disable()

    @classmethod
    def Disable(cls):
        Logger.Log("+=+=+ DisableTrainingTarget +=+=+", LogLevel.DEBUG)
        OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)
        Compendium.ClickOnTrainingTab()
        if not cls.NOT_SELECTED.Wait(200, 0, LoggerModule.LOG_WAIT):
            Logger.Log("Deselecting the Training Target", LogLevel.DEBUG)
            Compendium.ClickOnCompendiumOption(TrainingOptions.TRAINING_TARGET)
            Click(cls.SWITCH, 300)
            cls.CLEAR.Wait(501, 0, LoggerModule.LOG_WAIT)
            Click(cls.CLEAR, 300)
            Sleep(500)
            SendKey("Esc")
            Sleep(500)

            # If anything ever has been deselected, then it should be reselected
            cls.RESELECT = True
        else:
            Logger.Log("Training Target was already not selected! Proceeding.", LogLevel.DEBUG)
