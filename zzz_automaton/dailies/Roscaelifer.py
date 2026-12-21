from automaton_commons.LibCommon import Click, ClickUntil, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.Constants import Coffee
from zzz_automaton.dailies.LibDailies import DailyDescriptor, LibDailies
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back
from zzz_automaton.utils.hotkeys.Key import Key


class Roscaelifer:

    class MrRoar:
        SNACK_BOX = PixelDef("", Position.R, AspectRatio.U, "MrRoar.SNACK_BOX", {
            Resolution.FHD: [2000, 480, Offset.NONE],
            Resolution.QHD: [2749, 684, Offset.NONE]
        })

    class Store:
        CHOICE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Store.CHOICE", {
            Resolution.FHD: [2100, 660, Offset.NONE], Resolution.WUXGA: [2100, 780, Offset.NONE],
            Resolution.QHD: [2815, 888, Offset.NONE], Resolution.WQXGA: [2815, 1048, Offset.NONE]
        })

    @classmethod
    def GetDailies(cls):
        return [
            DailyDescriptor("roscaelifer.coffee", cls.GetCoffee, True),
            DailyDescriptor("roscaelifer.mrroar", cls.ClaimMrRoar, True),
            DailyDescriptor("roscaelifer.video", cls.VideoStore, True),
        ]

    @staticmethod
    def GetCoffee():
        Logger.Log("----> GetCoffee Roscaelifer Start", LogLevel.DEBUG)

        coffeeSelection = LibDailies.ReadCoffeeSelection()

        # Talk to Tin Master
        SendKey(Key.Interact)
        # Wait for the coffee choices to appear
        if ClickUntil(GetGameCenter(), LibDailies.COFFEE_CHOICE, 300, timeout=20000):
            Sleep(350)
            if coffeeSelection == Coffee.SPECIAL:
                SendKey("1")
            else:
                SendKey("2")
            # Wait for the coffee animation to start and become skippable
            if LibDailies.WaitForCoffee(Game.Dialogue.SKIP):
                # Necessary to avoid IsIngame being detected prior to the Confirm appearing
                LibDailies.WaitForCoffee()
        Logger.Log("<---- GetCoffee Roscaelifer End", LogLevel.DEBUG)

    @classmethod
    def ClaimMrRoar(cls):
        Logger.Log("----> ClaimMrRoar Roscaelifer Start", LogLevel.DEBUG)

        # Talk to the Mr. Roar
        SendKey(Key.Interact)
        # Wait for the snackbox selection screen
        if ClickUntil(GetGameCenter(), Back.NORMAL, 300, timeout=20000):
            Sleep(350)
            # Click on the snackbox
            Click(cls.MrRoar.SNACK_BOX, 400)
            # Click again twice to open it
            Click(GetGameCenter(), 1000)
            Click(GetGameCenter(), 500)
            Sleep(1000)
        Logger.Log("<---- ClaimMrRoar Roscaelifer End", LogLevel.DEBUG)

    @classmethod
    def VideoStore(cls):
        Logger.Log("----> VideoStore Roscaelifer Start", LogLevel.DEBUG)

        # Talk to Ninne
        SendKey(Key.Interact)
        Sleep(300)
        # Click until Ninne stops yapping
        if ClickUntil(GetGameCenter(), cls.Store.CHOICE, 300, timeout=20000):
            Sleep(350)
            SendKey("1")
            LibDailies.OpenVideoStore()
        Logger.Log("<---- VideoStore Roscaelifer End", LogLevel.DEBUG)
