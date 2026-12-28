from functools import partial

from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.launch.GameCore import GameCore
from automaton_commons.utils.login.AccountSettings import AccountSettings
from yorha import ClickUntil, ClickWhile
from zzz_automaton.Constants import CharacterIconPosition
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.reporting.Report import GlobalReport

# ================================================
# Functions that happens while you are "In Game"
# or want to return to it
#
# "In Game" means where you can move the character
# ================================================


class Game(GameCore):
    REPORT = GlobalReport

    PHONE_CIRCLE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Game.PHONE_CIRCLE", {
        Resolution.FHD: [2464, 83, Offset.NONE],
        Resolution.QHD: [3311, 111, Offset.NONE]
    })

    class Character:
        # The C letter of character button when the BP when SE is available:
        ICON_1 = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Game.Character.ICON_1", {
            Resolution.FHD: [1920, 134, Offset.NONE],
            Resolution.QHD: [2588, 179, Offset.NONE],
            Resolution.WQXGA: [2588, 179, Offset.NONE]
        })
        # The C letter of character button when BP is available and SE is >NOT< available:
        ICON_2 = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Game.Character.ICON_2", {
            Resolution.FHD: [2008, 134, Offset.NONE],
            Resolution.QHD: [2702, 179, Offset.NONE],
            Resolution.WQXGA: [2702, 179, Offset.NONE]
        })

    class BP:
        # The marks of the BP when SE is available:
        EX_ICON_1 = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.BP.EX_ICON_1", {
            Resolution.FHD: [2178, 52, Offset.NONE],
            Resolution.QHD: [2930, 69, Offset.NONE]
        })
        NEW_ICON_1 = PixelDef("0xFFFF02", Position.R, AspectRatio.U, "Game.BP.NEW_ICON_1", {
            Resolution.FHD: [2178, 52, Offset.NONE],
            Resolution.QHD: [2930, 69, Offset.NONE]
        })
        # The marks of the BP when the SE is >NOT< available:
        EX_ICON_2 = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.BP.EX_ICON_2", {
            Resolution.FHD: [2264, 52, Offset.NONE],
            Resolution.QHD: [3045, 69, Offset.NONE]
        })
        NEW_ICON_2 = PixelDef("0xFFFF02", Position.R, AspectRatio.U, "Game.BP.NEW_ICON_2", {
            Resolution.FHD: [2265, 52, Offset.NONE],
            Resolution.QHD: [3045, 69, Offset.NONE]
        })

    class Compendium:
        # The EX mark of the compendium when the BP and SE are available:
        EX_ICON_1 = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.Compendium.EX_ICON_1", {
            Resolution.FHD: [2093, 52, Offset.NONE],
            Resolution.QHD: [2812, 69, Offset.NONE]
        })
        # The EX mark of the compendium when the only one of BP or SE are available:
        EX_ICON_2 = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.Compendium.EX_ICON_2", {
            Resolution.FHD: [2180, 52, Offset.NONE],
            Resolution.QHD: [2929, 69, Offset.NONE]
        })
        # The EX mark of the compendium when the BP and SE are >NOT< available:
        EX_ICON_3 = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.Compendium.EX_ICON_3", {
            Resolution.FHD: [2265, 52, Offset.NONE],
            Resolution.QHD: [3050, 69, Offset.NONE]
        })

    class ShortcutWheel:
        # The EX mark of the first button from the right, which never moves
        EX_ICON = PixelDef("0xFF0100", Position.R, AspectRatio.U, "Game.ShortcutWheel.EX_ICON", {
            Resolution.FHD: [2431, 30, 2459, 53, Offset.NONE],
            Resolution.QHD: [3269, 40, 3304, 71, Offset.NONE]
        })

    class Dialogue:

        SKIP = PixelDef("0xFF5D00", Position.R, AspectRatio.U, "Dialogue.SKIP", {
            Resolution.FHD: [2000, 50, 2400, 300, Offset.NONE],
            Resolution.QHD: [2920, 0, 3440, 250, Offset.NONE]
        })

        MENU = PixelDef("0xB0D700", Position.R, AspectRatio.U, "Dialogue.MENU", {
            Resolution.FHD: [2000, 50, 2400, 300, Offset.NONE],
            Resolution.QHD: [2920, 0, 3440, 250, Offset.NONE]
        })

        # Tutorial buttons
        class Tutorial:
            CLOSE_DISABLED = PixelDef("0x616161", Position.C, AspectRatio.U, "Dialogue.Tutorial.CLOSE_DISABLED", {
                Resolution.FHD: [1790, 198, Offset.NONE],  # TODO
                Resolution.QHD: [2467, 290, 2575, 357,  Offset.NONE]
            })
            CLOSE_ENABLED = PixelDef("0xC01C00", Position.C, AspectRatio.U, "Dialogue.Tutorial.CLOSE_ENABLED", {
                Resolution.FHD: [1790, 198, Offset.NONE],  # TODO
                Resolution.QHD: [2467, 290, 2575, 357, Offset.NONE]
            })
            NEXT = PixelDef("",         Position.C, AspectRatio.U, "Dialogue.Tutorial.NEXT", {
                Resolution.FHD: [1450, 850, Offset.NONE],
                Resolution.QHD: [1948, 1133, Offset.NONE]
            })

    # There are several positions where the character icon could be, counting starting from the right
    # 7th position: BP is active and there's an active Spending Event (SE) - return 1
    # 6th position: Only one of BP or SE are active - return 2
    # 5th position: Neither BP or SE are active - return 3
    @classmethod
    def CharacterIconPositionChecker(cls):
        Logger.Log("+=+=+ Checking CharacterIconPositionChecker +=+=+", LogLevel.VERBOSE)
        # The little c button below the character Icon
        if cls.Character.ICON_1.Wait(51, 0, LoggerModule.LOG_WAIT):
            Logger.Log("---Both BP and SE are active", LogLevel.VERBOSE)
            return CharacterIconPosition.BP_AND_SE
        if cls.Character.ICON_2.Wait(52, 0, LoggerModule.LOG_WAIT):
            Logger.Log("---Only BP or SE is active", LogLevel.VERBOSE)
            return CharacterIconPosition.BP_OR_SE
        Logger.Log("---Neither BP or SE are active", LogLevel.VERBOSE)
        return CharacterIconPosition.NOTHING

    @classmethod
    def BattlePassEXChecker(cls):
        Logger.Log("+=+=+ Checking BattlePassEXChecker +=+=+", LogLevel.DEBUG)

        iconPosition = cls.CharacterIconPositionChecker()
        if iconPosition == CharacterIconPosition.BP_AND_SE:
            Logger.Log("Found comp BP in the 4th position (from the right)", LogLevel.VERBOSE)
            bpExPos = cls.BP.EX_ICON_1
            bpNewPos = cls.BP.NEW_ICON_1
        elif iconPosition == CharacterIconPosition.BP_OR_SE:
            Logger.Log("Found comp BP in the 3th position (from the right)", LogLevel.VERBOSE)
            bpExPos = cls.BP.EX_ICON_2
            bpNewPos = cls.BP.NEW_ICON_2
        else:
            Logger.Log("BP is not active", LogLevel.DEBUG)
            return False

        if bpExPos.Wait(51, 0, LoggerModule.LOG_WAIT):
            Logger.Log("BP is active and has an EX mark", LogLevel.DEBUG)
            return True
        else:
            if bpNewPos.Wait(502, 0, LoggerModule.LOG_WAIT):
                Logger.Log("BP is active and has a NEW! mark", LogLevel.DEBUG)
                return True
            else:
                Logger.Log("BP is active but couldn't find the pixel or there's no EX/NEW! mark", LogLevel.DEBUG)
                return False

    @classmethod
    def CompendiumEXChecker(cls):
        Logger.Log("+=+=+ Checking CompendiumEXChecker +=+=+", LogLevel.DEBUG)

        iconPosition = cls.CharacterIconPositionChecker()
        if iconPosition == CharacterIconPosition.BP_AND_SE:
            Logger.Log("Found comp EX in the 5th position (from the right)", LogLevel.VERBOSE)
            compExPos = cls.Compendium.EX_ICON_1
        elif iconPosition == CharacterIconPosition.BP_OR_SE:
            Logger.Log("Found comp EX in the 4th position (from the right)", LogLevel.VERBOSE)
            compExPos = cls.Compendium.EX_ICON_2
        else:
            Logger.Log("Found comp EX in the 3th position (from the right)", LogLevel.VERBOSE)
            compExPos = cls.Compendium.EX_ICON_3

        return bool(compExPos.Wait(53, 0, LoggerModule.LOG_WAIT))

    @classmethod
    def ShortcutWheelEXChecker(cls):
        Logger.Log("+=+=+ Checking ShortcutWheelEXChecker +=+=+", LogLevel.DEBUG)
        return bool(cls.ShortcutWheel.EX_ICON.Wait(1000, 0, LoggerModule.LOG_WAIT))

    # The account's end screen: 0 bag, 1 events, 2 characters
    @staticmethod
    def EndScreenChoice() -> int:
        return IniValidator.ValidateNumberOption(AccountSettings.Read("end_screen", 1), 2)

    # Everything ends in a screen that is nice to the CPU (checked via Task Manager)
    @classmethod
    def OpenEndScreen(cls) -> str:
        endScreen = cls.EndScreenChoice()
        bagKey = Key.Bag
        eventsKey = Key.Events
        charactersKey = Key.Characters

        if endScreen == 1:
            # Advantages: Focus on playing the game
            SendKey(eventsKey)
            return "Event Screen"
        if endScreen == 2:
            # Advantages: After farming -> can upgrade a character or their discs
            SendKey(charactersKey)
            return "Characters Screen"
        # Advantages: Battery in view, Materials in view
        SendKey(bagKey)
        return "Bag"

    @classmethod
    def SkipDialogue(cls):
        Logger.Log(" ---> SkipDialogue", LogLevel.DEBUG)

        click = partial(Click, speed=0, postDelay=0)

        # For Dialogue Scenes
        if cls.Dialogue.SKIP.Wait(25, 0, LoggerModule.LOG_WAIT):
            Logger.Log("Found a possible Skip for an normal Dialogue.", LogLevel.DEBUG)
            SendKey("Esc")
            if not Confirm.OPTIONS_2.Wait(600):
                return
        # For Dialogue Scenes that contain a SKIP button within a Menu
        elif cls.Dialogue.MENU.Wait(25, 0, LoggerModule.LOG_WAIT):
            Logger.Log("Found a Menu.", LogLevel.DEBUG)
            if not ClickUntil(cls.Dialogue.MENU, cls.Dialogue.SKIP, 40, timeout=1000, click=click, raiseOnTimeout=False):
                return
            if not ClickUntil(cls.Dialogue.SKIP, Confirm.OPTIONS_2, 40, timeout=1800, click=click, raiseOnTimeout=False):
                return
        else:
            cls._HandleOtherScreens(click)
            return

        # Click again and again until button is responsive
        ClickWhile(Confirm.OPTIONS_2, Confirm.OPTIONS_2, 60, click=click)
        Logger.Log(" <--- SkipDialogue", LogLevel.DEBUG)

    @classmethod
    def _HandleOtherScreens(cls, click):
        # Go back!
        if Back.NORMAL.Wait(25):
            SendKey("Esc")
        # Skip tutorials
        elif cls.Dialogue.Tutorial.CLOSE_DISABLED.Wait(25, 0, LoggerModule.LOG_WAIT) or cls.Dialogue.Tutorial.CLOSE_ENABLED.Wait(25, 0, LoggerModule.LOG_WAIT):
            Logger.Log("Found a possible Skip for a Tutorial", LogLevel.DEBUG)
            tutorial = cls.Dialogue.Tutorial
            ClickWhile(tutorial.NEXT, tutorial.CLOSE_DISABLED, 25, timeout=15000, click=click, retryMs=200)
            if tutorial.CLOSE_ENABLED.Wait(300):
                SendKey("Esc")
        # Sometimes, a popup appears in the middle when you unlock or complete things
        elif Confirm.DEFAULT.Wait(1, 0, LoggerModule.LOG_WAIT):
            return

        Logger.Log(" <--- SkipDialogue", LogLevel.DEBUG)
