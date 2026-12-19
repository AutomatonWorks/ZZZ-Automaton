from automaton_commons.LibCommon import Click, SendKey, SendKeyUntil
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.ScreenNav import IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.types.PixelGroup import AllOf
from automaton_commons.utils.Logger import Logger, LogLevel
from automaton_commons.utils.LoginCore import LoginCore
from yorha import Sleep
from zzz_automaton.Constants import Vector
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm, FindAndClick, GetMoreFeaturesMenu


class LoginManager(LoginCore):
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
        Resolution.FHD: [1637, 252, Offset.NONE],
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

    CAPTCHA_POPUP = PixelDef("0x5381FD", Position.C, AspectRatio.U, "Login.CAPTCHA_POPUP", {
        Resolution.FHD: [1280, 286, Offset.NONE],
        Resolution.QHD: [1720, 381, Offset.NONE]
    })
    MAINTENANCE_ALERT = PixelDef("0xB0D700", Position.C, AspectRatio.U, "Login.MAINTENANCE_ALERT", {
        Resolution.FHD: [1327, 900, Offset.NONE],
        Resolution.QHD: [1767, 873, Offset.NONE]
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
        Sleep(200)
        FindAndClick(cls.Logout.MORE_BUTTON, Vector.X)
        Sleep(200)
        cls.FindLogOutButton()
        Sleep(200)
        Confirm.OPTIONS_2.Click(300)

        IsInScreen(cls.COGWHEEL, 20000)
        # Sleep for a while until the spinning icon in the middle of the screen disappears.
        Sleep(2000)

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
            Click(tile, 100)
            Sleep(300)
            if not Back.FEATURES_MENU.Wait(100):
                Logger.Log(f"Logout button clicked at index {i}", LogLevel.DEBUG)
                return None

        Logger.Log("Logout button not found.", LogLevel.ERROR)
        return None

    @classmethod
    def IsLoginReloaded(cls):
        return cls.SAVED_LOGIN_BOX.Wait(50) or cls.INPUT_LOGIN_BOX.Wait(50)

    @classmethod
    def SwitchSavedAccount(cls):
        Logger.Log("Click on the switch button", LogLevel.VERBOSE)
        Click(cls.ACCOUNT_SWITCHER, 100)

        if cls.CONFIRM_SWITCH.Wait(500):
            Logger.Log("Click on the Confirm button", LogLevel.VERBOSE)
            Click(cls.CONFIRM_SWITCH, 800)

            Logger.Log("Click on the OK button", LogLevel.VERBOSE)
            Confirm.OPTIONS_2.Click(300)

            cls.WaitLogOutReload()

            if cls.SAVED_LOGIN_BOX.Wait(500):
                Logger.Log("Click on LOG INTO ANOTHER button", LogLevel.VERBOSE)
                Click(cls.LOG_INTO_ANOTHER)
                if not cls.LOGIN_FORM.Wait(5000):
                    Logger.Log("Email form not shown after LOG INTO ANOTHER, clicking again", LogLevel.VERBOSE)
                    Click(cls.LOG_INTO_ANOTHER)

    @classmethod
    def LoginBox(cls):
        return cls.LOGIN_FORM

    @classmethod
    def CaptchaPopup(cls):
        return cls.CAPTCHA_POPUP

    @classmethod
    def EulaPopup(cls):
        return cls.EULA.POPUP

    @classmethod
    def MaintenancePopup(cls):
        return cls.MAINTENANCE_ALERT

    @classmethod
    def FocusEmailField(cls):
        Click(cls.EMAIL_FIELD)

    @classmethod
    def ClickStartGame(cls):
        Click(cls.START_GAME, 300)

    @classmethod
    def ClickEulaAccept(cls):
        Click(cls.EULA.AGREE_ALL, 300)
        Click(cls.EULA.ACCEPT, 300)

    @classmethod
    def OnLoginScreen(cls):
        Click(cls.VCR)

    @classmethod
    def AdvanceLogin(cls):
        Click(cls.VCR)

    # A game closed mid-combat or mid Hollow Zero reopens asking to go back to it: always no. During login it is the
    # only Cancel + Confirm popup with the green Confirm (update, maintenance and account switch use 0xB0D700).
    @classmethod
    def AnswerWorldPopup(cls, waitMs):
        if not Confirm.CancelOptions2(max(50, waitMs)):
            return False
        Logger.Log("Declined the prompt to resume the last fight", LogLevel.INFO)
        return True

    # For when an update occurs that has to be confirmed
    @classmethod
    def AcceptUpdateNotice(cls):
        if cls.UPDATE_GAME.Wait(50):
            Sleep(50)
            Click(cls.UPDATE_GAME)

    # Skip Boopon or Pull Events
    @classmethod
    def DismissEventPopup(cls):
        if Back.NORMAL.Wait(100):
            SendKey("Esc")
            Sleep(500)
