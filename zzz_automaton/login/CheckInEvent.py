import numpy as np

from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, IsUltrawide, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.screen.navigation.ScreenNav import WaitGone
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep, TickCount
from yorha.vision.PixelGroup import AnyOf
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm

STRIP_READY_MS = 1500
STRIP_POLL_MS = 100
CLAIM_ATTEMPTS = 3
OBTAINED_MS = 2500
# a screen that is still sliding in ignores Esc: press again this soon
ESC_RETRY_MS = 400
NEXT_SCREEN_MS = 1500
LEAVE_MS = 10000


class CheckInEvent:
    # Not letterboxed on 16:10 like the menus: Back.NORMAL looks lower there
    BACK_UNBOXED = PixelDef("0xC01C00", Position.L, AspectRatio.U, "CheckInEvent.BACK_UNBOXED", {
        Resolution.FHD: [115, 60, Offset.NONE],
        Resolution.QHD: [155, 80, Offset.NONE]
    })
    BACK = AnyOf(Back.NORMAL, BACK_UNBOXED)
    # The strips' row, from the first card to the last. 16:9 and 16:10 show fewer cards, the last one always in view.
    STRIPS_ULTRAWIDE = PixelDef("", Position.C, AspectRatio.U, "CheckInEvent.STRIPS_ULTRAWIDE", {
        Resolution.FHD: [740, 772, 2380, 805, Offset.NONE],
        Resolution.QHD: [990, 1030, 3180, 1074, Offset.NONE]
    })
    STRIPS_WIDE = PixelDef("", Position.C, AspectRatio.W, "CheckInEvent.STRIPS_WIDE", {
        Resolution.FHD: [640, 772, 1845, 805, Offset.NONE],
        Resolution.QHD: [853, 1030, 2460, 1074, Offset.NONE]
    })
    # Other events stack the cards: days 1 to 3 above, 4 to 6 below, and a tall day 7 whose strip is in the lower row
    UPPER_STRIPS_ULTRAWIDE = PixelDef("", Position.C, AspectRatio.U, "CheckInEvent.UPPER_STRIPS_ULTRAWIDE", {
        Resolution.FHD: [1526, 551, 2489, 581, Offset.NONE],
        Resolution.QHD: [2050, 735, 3345, 775, Offset.NONE]
    })
    UPPER_STRIPS_WIDE = PixelDef("", Position.C, AspectRatio.W, "CheckInEvent.UPPER_STRIPS_WIDE", {
        Resolution.FHD: [855, 551, 1905, 581, Offset.NONE],
        Resolution.QHD: [1140, 735, 2540, 775, Offset.NONE]
    })
    LOWER_STRIPS_ULTRAWIDE = PixelDef("", Position.C, AspectRatio.U, "CheckInEvent.LOWER_STRIPS_ULTRAWIDE", {
        Resolution.FHD: [1526, 817, 2489, 850, Offset.NONE],
        Resolution.QHD: [2050, 1090, 3345, 1133, Offset.NONE]
    })
    LOWER_STRIPS_WIDE = PixelDef("", Position.C, AspectRatio.W, "CheckInEvent.LOWER_STRIPS_WIDE", {
        Resolution.FHD: [855, 817, 1905, 850, Offset.NONE],
        Resolution.QHD: [1140, 1090, 2540, 1133, Offset.NONE]
    })
    ROWS_ULTRAWIDE = (STRIPS_ULTRAWIDE, UPPER_STRIPS_ULTRAWIDE, LOWER_STRIPS_ULTRAWIDE)
    ROWS_WIDE = (STRIPS_WIDE, UPPER_STRIPS_WIDE, LOWER_STRIPS_WIDE)
    # B, G, R. The strip to claim can pulse between yellow and lime
    CLAIM_COLOR = (0x00, 0xCA, 0xC6)
    CLAIM_VARIATION = 64
    # the rest is the text on it
    CLAIM_SHARE = 0.5

    # Centre of the strip that can be claimed, None without one
    @classmethod
    def FindClaim(cls):
        rows = cls.ROWS_ULTRAWIDE if IsUltrawide() else cls.ROWS_WIDE
        share, claim = max((cls.BestInRow(row) for row in rows), key=lambda found: found[0])
        return claim if (share >= cls.CLAIM_SHARE) else None

    # How much of the most claimable card-wide run of a row has the claim colour, and its centre
    @classmethod
    def BestInRow(cls, row):
        strips = row.Get()
        if not strips:
            return 0.0, None
        left, top = strips.GetTopLeftCoords()
        right, bottom = strips.GetBottomRightCoords()
        pixels = ScreenSnapshot.LiveArea(left, top, right, bottom).pixels[:, :, :3].astype(np.int16)
        cardWidth = int(Offset.CHECK_IN_CARD_WIDTH.Get())
        if pixels.shape[1] < cardWidth:
            return 0.0, None
        matches = np.all(np.abs(pixels - cls.CLAIM_COLOR) <= cls.CLAIM_VARIATION, axis=2)
        summed = np.concatenate(([0.0], np.cumsum(matches.mean(axis=0))))
        shares = (summed[cardWidth:] - summed[:-cardWidth]) / cardWidth
        best = int(np.argmax(shares))
        return float(shares[best]), [int(left) + best + (cardWidth // 2), int((top + bottom) // 2)]

    @classmethod
    def WaitClaim(cls, timeout):
        start = TickCount()
        while True:
            claim = cls.FindClaim()
            if claim or ((TickCount() - start) >= timeout):
                return claim
            Sleep(STRIP_POLL_MS)

    # Claims the day's reward, which leaves its popup open. False with nothing claimed.
    @classmethod
    def Claim(cls) -> bool:
        for _ in range(CLAIM_ATTEMPTS):
            claim = cls.WaitClaim(STRIP_READY_MS)
            if not claim:
                Logger.Log("Login event with nothing to claim", LogLevel.DEBUG)
                return False
            if DryRun.Skip("claim the login event reward", claim):
                return False
            Click(claim)
            if Confirm.OPTION_1.Wait(OBTAINED_MS):
                Logger.Log("Claimed the login event reward", LogLevel.DEBUG)
                return True
        Logger.Log("The login event reward did not show after Claim", LogLevel.ERROR)
        return False

    # Esc out of the reward popup and the event. Ends with the event: another one may open behind it.
    @classmethod
    def Leave(cls) -> bool:
        screen = AnyOf(Game.PHONE_CIRCLE, Confirm.OPTION_1, cls.BACK)
        deadline = TickCount() + LEAVE_MS
        while TickCount() < deadline:
            if (not screen.Wait(NEXT_SCREEN_MS)) or (screen.matched is Game.PHONE_CIRCLE):
                return True
            shown = screen.matched
            SendKey("Esc")
            if WaitGone(shown, ESC_RETRY_MS) and (shown is cls.BACK):
                return True
        Logger.Log("The login event did not close", LogLevel.ERROR)
        return False
