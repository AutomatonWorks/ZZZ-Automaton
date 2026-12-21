from automaton_commons.LibCommon import Click
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


class Mail:
    TAB_WHEEL = PixelDef("0xD1D3D0", Position.C, AspectRatio.U, "Mail.TAB_WHEEL", {
        Resolution.FHD: [1150, 400, Offset.NONE],
        Resolution.QHD: [1545, 533, Offset.NONE]
    })
    CLAIM_ALL = PixelDef("0xFFC300", Position.L, AspectRatio.U, "Mail.CLAIM_ALL", {
        Resolution.FHD: [105, 1025, Offset.NONE],
        Resolution.QHD: [141, 1367, Offset.NONE]
    })
    CLAIM = PixelDef("",         Position.R, AspectRatio.U, "Mail.CLAIM", {
        Resolution.FHD: [2400, 1026, Offset.NONE],
        Resolution.QHD: [3225, 1368, Offset.NONE]
    })

    @classmethod
    def _CheckMail(cls):
        Logger.Log("+++ CheckMail Start", LogLevel.DEBUG)

        if IsInScreen(Game.PHONE_CIRCLE, 20000):
            wheelKey = Key.ShortcutWheel
            Send("{" + wheelKey + " down}")
            Sleep(400)
            if not cls.TAB_WHEEL.Wait(100):
                Click(cls.TAB_WHEEL)
                Send("{" + wheelKey + " up}")
                return True
            else:
                Send("{" + wheelKey + " up}")
                GlobalReport.AddItem("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)
                return False

    # Dead code: nothing calls it
    @classmethod
    def _ClaimMail(cls):
        # Waits until the "Claim" button is visible
        if cls.CLAIM.Wait(6000, 0, LoggerModule.LOG_WAIT):
            Click(cls.CLAIM, 300)

    @classmethod
    def ClaimAllMail(cls):
        if cls._CheckMail():
            Logger.Log("+++ ClaimAllMail Start", LogLevel.DEBUG)

            # Waits until the "Claim all" button is visible
            if cls.CLAIM_ALL.Wait(6000):
                if not DryRun.Skip("claim all mail", cls.CLAIM_ALL):
                    Click(cls.CLAIM_ALL, 300)
                GlobalReport.AddItem("done", Report.EMAIL)
            else:
                GlobalReport.AddItem("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)
            BackToScreen(Game.PHONE_CIRCLE, 10, 500, 0)
