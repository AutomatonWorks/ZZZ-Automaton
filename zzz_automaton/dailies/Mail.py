from automaton_commons.LibCommon import Click
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen, WaitGone
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

WHEEL_ATTEMPTS = 4
WHEEL_OPEN_MS = 1000
WHEEL_RETRY_MS = 250
# the icons fade in just after the wheel
NO_MAIL_MS = 400
ICON_CLICKS = 3
WHEEL_GONE_MS = 1000
MAIL_ATTEMPTS = 3


class Mail:
    # The yellow arrow in the middle of the open wheel, there whatever the shortcuts are
    WHEEL_OPEN = PixelDef("0xFFFF00", Position.C, AspectRatio.U, "Mail.WHEEL_OPEN", {
        Resolution.FHD: [1280, 511, Offset.NONE],
        Resolution.QHD: [1720, 681, Offset.NONE]
    })
    # The mail icon in the wheel is this grey only when there is no new mail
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
            # The game drops the key for a moment after coming back from a menu
            for _ in range(WHEEL_ATTEMPTS):
                Send("{" + wheelKey + " down}")
                try:
                    if cls.WHEEL_OPEN.Wait(WHEEL_OPEN_MS):
                        return cls._OpenFromWheel()
                finally:
                    Send("{" + wheelKey + " up}")
                Sleep(WHEEL_RETRY_MS)
            Logger.Log("The shortcut wheel did not open, mail not checked", LogLevel.ERROR)
            GlobalReport.AddItem("failed", Report.EMAIL, Report.WHEEL_NOT_OPENED)
        else:
            Logger.Log("The city screen did not show up, mail not checked", LogLevel.ERROR)
            GlobalReport.AddItem("failed", Report.EMAIL, Report.CITY_NOT_SHOWN)
        return False

    @classmethod
    def _OpenFromWheel(cls):
        if cls.TAB_WHEEL.Wait(NO_MAIL_MS):
            GlobalReport.AddItem("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)
            return False
        # the game loses a click now and then: the wheel is still open after it
        for _ in range(ICON_CLICKS):
            Click(cls.TAB_WHEEL)
            # the key stays held meanwhile: letting go early can close the wheel without opening the mail
            if WaitGone(cls.WHEEL_OPEN, WHEEL_GONE_MS):
                break
        return True

    # Dead code: nothing calls it
    @classmethod
    def _ClaimMail(cls):
        # Waits until the "Claim" button is visible
        if cls.CLAIM.Wait(6000, 0, LoggerModule.LOG_WAIT):
            Click(cls.CLAIM, 300)

    @classmethod
    def ClaimAllMail(cls):
        for _ in range(MAIL_ATTEMPTS):
            if not cls._CheckMail():
                return
            Logger.Log("+++ ClaimAllMail Start", LogLevel.DEBUG)

            # Waits until the "Claim all" button is visible
            if cls.CLAIM_ALL.Wait(6000):
                if not DryRun.Skip("claim all mail", cls.CLAIM_ALL):
                    Click(cls.CLAIM_ALL, 300)
                GlobalReport.AddItem("done", Report.EMAIL)
            elif IsInScreen(Game.PHONE_CIRCLE, 100):
                Logger.Log("The mail screen did not open", LogLevel.DEBUG)
                continue
            else:
                GlobalReport.AddItem("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)
            BackToScreen(Game.PHONE_CIRCLE, 10, 500, 0)
            return
        Logger.Log("The mail screen did not open, mail not checked", LogLevel.ERROR)
        GlobalReport.AddItem("failed", Report.EMAIL, Report.MAIL_NOT_OPENED)
