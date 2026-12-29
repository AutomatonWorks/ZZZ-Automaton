from automaton_commons.LibCommon import Click, ClickUntil, ClickWhile, ResolveClickCoords, SendKeyUntil
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.screen.navigation.ScreenNav import UI_TIMEOUT_MS, IsInScreen, WaitGone
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.LoginCore import LoginCore
from yorha import Sleep, TickCount
from yorha.vision.PixelGroup import AllOf, AnyOf
from zzz_automaton.Constants import Vector
from zzz_automaton.login.CheckInEvent import CheckInEvent
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm, FindAndClick, GetMoreFeaturesMenu


class LoginManager(LoginCore):
    MORE_FEATURES_MS = 5000
    CONFIRM_SWITCH_MS = 5000

    SERVER_SELECTOR = PixelDef("0x313131", Position.C, AspectRatio.U, "Login.SERVER_SELECTOR", {
        Resolution.FHD: [1300, 972, Offset.NONE],
        Resolution.QHD: [1747, 1296, Offset.NONE]
    })
    COGWHEEL = PixelDef("0x313131", Position.R, AspectRatio.U, "Login.COGWHEEL", {
        Resolution.FHD: [2398, 850, Offset.SCREEN_RATIO.Neg()], Resolution.WUXGA: [2398, 931, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [3222, 1133, Offset.SCREEN_RATIO.Neg()], Resolution.WQXGA: [3343, 1241, Offset.NONE]
    })
    ACCOUNT_SWITCHER = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Login.ACCOUNT_SWITCHER", {
        Resolution.FHD: [2400, 1005, Offset.SCREEN_RATIO.Neg()], Resolution.WUXGA: [2400, 1103, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [3225, 1340, Offset.SCREEN_RATIO.Neg()], Resolution.WQXGA: [3225, 1471, Offset.SCREEN_RATIO.Neg()]
    })
    CONFIRM_SWITCH = PixelDef("0xB0D700", Position.C, AspectRatio.U, "Login.CONFIRM_SWITCH", {
        Resolution.FHD: [1325, 644, Offset.NONE],
        Resolution.QHD: [1780, 859, Offset.NONE]
    })
    VCR = PixelDef("", Position.C, AspectRatio.U, "Login.VCR", {
        Resolution.FHD: [1280, 900, Offset.NONE],
        Resolution.QHD: [1720, 1200, Offset.NONE]
    })
    UPDATE_GAME = PixelDef("0xB0D700", Position.C, AspectRatio.U, "Login.UPDATE_GAME", {
        Resolution.FHD: [1169, 643, Offset.NONE],
        Resolution.QHD: [1571, 857, Offset.NONE]
    })
    SAVED_LOGIN_BOX = PixelDef("0x313131", Position.C, AspectRatio.U, "Login.SAVED_LOGIN_BOX", {
        Resolution.FHD: [1300, 592, Offset.NONE],
        Resolution.QHD: [1747, 789, Offset.NONE]
    })
    INPUT_LOGIN_BOX = PixelDef("0x313131", Position.C, AspectRatio.U, "Login.INPUT_LOGIN_BOX", {
        Resolution.FHD: [1300, 638, Offset.NONE],
        Resolution.QHD: [1747, 851, Offset.NONE]
    })
    # the email form's close button: loading screens also read 0x313131 at INPUT_LOGIN_BOX
    LOGIN_CLOSE = PixelDef("0xC01B00", Position.C, AspectRatio.U, "Login.LOGIN_CLOSE", {
        Resolution.FHD: [1660, 240, Offset.NONE],
        Resolution.QHD: [2200, 336, Offset.NONE]
    })
    LOGIN_FORM = AllOf(INPUT_LOGIN_BOX, LOGIN_CLOSE)
    LOG_INTO_ANOTHER = PixelDef("0x313131", Position.C, AspectRatio.U, "Login.LOG_INTO_ANOTHER", {
        Resolution.FHD: [1300, 720, Offset.NONE],
        Resolution.QHD: [1747, 960, Offset.NONE]
    })
    EMAIL_FIELD = PixelDef("", Position.C, AspectRatio.U, "Login.EMAIL_FIELD", {
        Resolution.FHD: [1300, 396, Offset.NONE],
        Resolution.QHD: [1747, 528, Offset.NONE]
    })
    # empty spot of the dialog's header: a click there takes the focus off the fields without closing anything
    LOGIN_HEADER = PixelDef("", Position.C, AspectRatio.U, "Login.LOGIN_HEADER", {
        Resolution.FHD: [1013, 267, Offset.NONE],
        Resolution.QHD: [1360, 356, Offset.NONE]
    })
    START_GAME = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Login.START_GAME", {
        Resolution.FHD: [1300, 671, Offset.NONE],
        Resolution.QHD: [1747, 895, Offset.NONE]
    })

    class Logout:
        MORE_BUTTON = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Logout.MORE_BUTTON", {
            Resolution.FHD: [663, 970, Offset.NONE],
            Resolution.QHD: [891, 1293, Offset.NONE]
        })

    class EULA:
        # the ring of "Agree to all the following": the close button moves with the title's line count
        POPUP = PixelDef("0xC6FF00", Position.C, AspectRatio.U, "EULA.POPUP", {
            Resolution.FHD: [940, 550, Offset.NONE],
            Resolution.QHD: [1263, 733, Offset.NONE]
        })
        AGREE_ALL = PixelDef("", Position.C, AspectRatio.U, "EULA.AGREE_ALL", {
            Resolution.FHD: [940, 550, Offset.NONE],
            Resolution.QHD: [1263, 733, Offset.NONE]
        })
        ACCEPT = PixelDef("", Position.C, AspectRatio.U, "EULA.ACCEPT", {
            Resolution.FHD: [1440, 775, Offset.NONE],
            Resolution.QHD: [1935, 1033, Offset.NONE]
        })

    PUZZLE_STRIP_ULTRAWIDE = PixelDef("0x5381FD", Position.C, AspectRatio.U, "Login.PUZZLE_STRIP_ULTRAWIDE", {
        Resolution.FHD: [1280, 286, Offset.NONE],
        Resolution.QHD: [1720, 381, Offset.NONE]
    })
    # the popup is smaller on 16:9 and 16:10, so its top strip sits lower
    PUZZLE_STRIP_WIDE = PixelDef("0x5381FD", Position.C, AspectRatio.W, "Login.PUZZLE_STRIP_WIDE", {
        Resolution.FHD: [960, 349, Offset.NONE],
        Resolution.QHD: [1280, 466, Offset.NONE]
    })
    PUZZLE_POPUP = AnyOf(PUZZLE_STRIP_ULTRAWIDE, PUZZLE_STRIP_WIDE)
    MAINTENANCE_ALERT = PixelDef("0xB0D700", Position.C, AspectRatio.U, "Login.MAINTENANCE_ALERT", {
        Resolution.FHD: [1327, 900, Offset.NONE],
        Resolution.QHD: [1767, 873, Offset.NONE]
    })

    # the black banner at the top where the login says what went wrong; its text scrolls, so any part of it counts
    LOGIN_NOTICE = PixelDef("", Position.C, AspectRatio.U, "Login.LOGIN_NOTICE", {
        Resolution.FHD: [1031, 63, 1529, 102, Offset.NONE],
        Resolution.QHD: [1388, 84, 2052, 136, Offset.NONE]
    })

    @classmethod
    def IsInLoginScreen(cls, delay):
        return cls.COGWHEEL.Wait(delay)

    @classmethod
    def InGameScreen(cls):
        return Game.PHONE_CIRCLE

    @classmethod
    def LeaveToLoginScreen(cls):
        SendKeyUntil("Esc", Back.NORMAL)
        cls.OpenMoreFeatures()
        cls.FindLogOutButton()
        cls.AcceptConfirmPopup()
        IsInScreen(cls.COGWHEEL, 20000)

    # The bottom bar slides in after the menu's back button: scan for More again until its menu opens.
    @classmethod
    def OpenMoreFeatures(cls):
        start = TickCount()
        while not (FindAndClick(cls.Logout.MORE_BUTTON, Vector.X, startDelay=0) and Back.FEATURES_MENU.Wait(1500)):
            if (TickCount() - start) >= cls.MORE_FEATURES_MS:
                raise RuntimeError(f"More features menu not open after {cls.MORE_FEATURES_MS} ms")

    # The buttons slide in and drop clicks until they settle: click until the popup is gone.
    @staticmethod
    def AcceptConfirmPopup():
        Confirm.OPTIONS_2.Wait(3000)
        ClickWhile(Confirm.OPTIONS_2, Confirm.OPTIONS_2, settleMs=250)

    @classmethod
    def FindLogOutButton(cls):
        Logger.Log("+=+=+ FindLogOutButton +=+=+", LogLevel.DEBUG)

        buttonArray = GetMoreFeaturesMenu()

        # We know that currently logoff button is not the 15th button, (it's the 11th)
        # so we apply negative offset to speed thing up a bit
        negativeButtonOffset = 4
        count = len(buttonArray) - negativeButtonOffset
        if count <= 0:
            Logger.Log("No buttons found in More Features menu.", LogLevel.ERROR)
            return False

        for step in range(1, count + 1):
            i = count - step + 1
            tile = buttonArray[i - 1]
            Click(tile)
            if WaitGone(Back.FEATURES_MENU, 400):
                Logger.Log(f"Logout button clicked at index {i}", LogLevel.DEBUG)
                return None

        Logger.Log("Logout button not found.", LogLevel.ERROR)
        return None

    @classmethod
    def IsLoginReloaded(cls):
        return cls.SAVED_LOGIN_BOX.Wait(50) or cls.LOGIN_FORM.Wait(50)

    # Right after the logout a spinner swallows clicks: click the switcher until it asks to confirm.
    # The "Exit and save login information" popup after it only shows in some states.
    @classmethod
    def SwitchSavedAccount(cls):
        Logger.Log("Click on the switch button", LogLevel.VERBOSE)
        ClickUntil(cls.ACCOUNT_SWITCHER, cls.CONFIRM_SWITCH, 500, 0, 10000)
        Logger.Log("Click on the Confirm button", LogLevel.VERBOSE)
        cls.ConfirmSwitch()
        afterConfirm = AnyOf(Confirm.OPTIONS_2, cls.SAVED_LOGIN_BOX, cls.LOGIN_FORM)
        if afterConfirm.Wait(UI_TIMEOUT_MS) and (afterConfirm.matched is Confirm.OPTIONS_2):
            Logger.Log("Click on the OK button", LogLevel.VERBOSE)
            ClickWhile(Confirm.OPTIONS_2, Confirm.OPTIONS_2, settleMs=250)

        cls.WaitLogOutReload()

        if cls.SAVED_LOGIN_BOX.Wait(500):
            Logger.Log("Click on LOG INTO ANOTHER button", LogLevel.VERBOSE)
            ClickUntil(cls.LOG_INTO_ANOTHER, cls.LOGIN_FORM, 1500, 0, 6000)

    # The saved-account box can open right under OK, and its Start game lights up like OK under the cursor
    # (clicking it logs the same account back in): park the cursor on the switcher after every click.
    @classmethod
    def ConfirmSwitch(cls):
        start = TickCount()
        while cls.CONFIRM_SWITCH.Wait(500):
            if (TickCount() - start) >= cls.CONFIRM_SWITCH_MS:
                raise RuntimeError(f"Switch confirmation still shown after {cls.CONFIRM_SWITCH_MS} ms")
            Click(cls.CONFIRM_SWITCH)
            parkX, parkY = ResolveClickCoords(cls.ACCOUNT_SWITCHER)
            MouseMove(parkX, parkY, 0)

    @classmethod
    def LoginBox(cls):
        return cls.LOGIN_FORM

    @classmethod
    def PuzzlePopup(cls):
        return cls.PUZZLE_POPUP

    @classmethod
    def EulaPopup(cls):
        return cls.EULA.POPUP

    @classmethod
    def MaintenancePopup(cls):
        return cls.MAINTENANCE_ALERT

    # Clicking into a field only selects its text when it comes from outside: unfocus first.
    @classmethod
    def FocusEmailField(cls):
        Click(cls.LOGIN_HEADER)
        Click(cls.EMAIL_FIELD)

    @classmethod
    def ClickStartGame(cls):
        Click(cls.START_GAME, 300)

    @classmethod
    def ClickEulaAccept(cls):
        Click(cls.EULA.AGREE_ALL, 300)
        Click(cls.EULA.ACCEPT, 300)

    @classmethod
    def BeginLogin(cls):
        ready = AnyOf(cls.PUZZLE_POPUP, cls.EULA.POPUP, cls.LOGIN_FORM, cls.COGWHEEL)
        if not ready.Wait(cls.LOGIN_SCREEN_MS):
            return False
        if ready.matched is cls.COGWHEEL:
            Click(cls.VCR)
        return True

    # An event that opened since the last look may have a reward: the click could close it unclaimed
    @classmethod
    def AdvanceLogin(cls):
        if not CheckInEvent.BACK.Wait(1):
            Click(cls.VCR)

    # A game closed mid-combat or mid Hollow Zero reopens asking to go back to it: always no. During login it is the
    # only Cancel + Confirm popup with the green Confirm (update, maintenance and account switch use 0xB0D700).
    @classmethod
    def AnswerWorldPopup(cls, waitMs):
        popup = AnyOf(Confirm.OPTIONS_2, CheckInEvent.BACK)
        if not popup.Wait(max(50, waitMs)):
            return cls.IsHudCovered(waitMs)
        if popup.matched is CheckInEvent.BACK:
            CheckInEvent.Claim()
            return CheckInEvent.Leave()
        if not Confirm.CancelOptions2():
            return False
        Logger.Log("Declined the prompt to resume the last fight", LogLevel.INFO)
        return True

    # The HUD was seen, but a screen we do not know opened over it: the login goes on clicking until it is back
    @classmethod
    def IsHudCovered(cls, waitMs) -> bool:
        if (waitMs <= 0) or cls.InGameScreen().Wait(1):
            return False
        Logger.Log("Something opened over the game after login", LogLevel.DEBUG)
        return True

    # For when an update occurs that has to be confirmed
    @classmethod
    def AcceptUpdateNotice(cls):
        if cls.UPDATE_GAME.Wait(50):
            Sleep(50)
            Click(cls.UPDATE_GAME)
