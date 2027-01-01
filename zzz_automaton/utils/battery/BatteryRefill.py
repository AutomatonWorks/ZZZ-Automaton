import re

from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, ClickWhile, SendKey
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.State import State
from zzz_automaton.utils.reporting.Report import GlobalReport

# The "Restore Battery Charge" dialog and the Quick Use window it opens, spent from the run's
# RefillBudget. Coordinates are 21:9 (2560x1080 and 3440x1440 captures).

# Restore dialog: the subtitle names the selected slot, which is what keeps Polychromes out
SUBTITLE = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.SUBTITLE", {
    Resolution.FHD: [640, 400, 1920, 440, Offset.NONE],
    Resolution.QHD: [860, 535, 2580, 590, Offset.NONE],
})
BBC_SLOT = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.BBC_SLOT", {
    Resolution.FHD: [1138, 509, Offset.NONE],
    Resolution.QHD: [1531, 679, Offset.NONE],
})
EB_SLOT = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.EB_SLOT", {
    Resolution.FHD: [1279, 509, Offset.NONE],
    Resolution.QHD: [1718, 679, Offset.NONE],
})
BBC_OWNED = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.BBC_OWNED", {
    Resolution.FHD: [1082, 579, 1197, 604, Offset.NONE],
    Resolution.QHD: [1453, 771, 1608, 805, Offset.NONE],
})
EB_OWNED = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.EB_OWNED", {
    Resolution.FHD: [1222, 579, 1338, 604, Offset.NONE],
    Resolution.QHD: [1643, 771, 1797, 805, Offset.NONE],
})
# Without Backup Battery Charge the game drops its slot and centres the two left
EB_SLOT_NO_BBC = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.EB_SLOT_NO_BBC", {
    Resolution.FHD: [1209, 509, Offset.NONE],
    Resolution.QHD: [1625, 679, Offset.NONE],
})
EB_OWNED_NO_BBC = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.EB_OWNED_NO_BBC", {
    Resolution.FHD: [1152, 579, 1268, 604, Offset.NONE],
    Resolution.QHD: [1549, 771, 1703, 805, Offset.NONE],
})
EB_RIM_NO_BBC = PixelDef("0xE900FF", Position.C, AspectRatio.U, "BatteryRefill.EB_RIM_NO_BBC", {
    Resolution.FHD: [1209, 560, Offset.NONE],
    Resolution.QHD: [1625, 747, Offset.NONE],
})
POLYCHROME_RIM_NO_BBC = PixelDef("0xFFB500", Position.C, AspectRatio.U, "BatteryRefill.POLYCHROME_RIM_NO_BBC", {
    Resolution.FHD: [1350, 560, Offset.NONE],
    Resolution.QHD: [1813, 747, Offset.NONE],
})
RESTORE_CONFIRM = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "BatteryRefill.RESTORE_CONFIRM", {
    Resolution.FHD: [1322, 766, Offset.NONE],
    Resolution.QHD: [1776, 1021, Offset.NONE],
})
RESTORE_CANCEL = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.RESTORE_CANCEL", {
    Resolution.FHD: [1126, 778, Offset.NONE],
    Resolution.QHD: [1543, 1037, Offset.NONE],
})

# Quick Use: "<item> x <owned>" title, the preselected quantity, Confirm and the red X
QUICK_USE_CLOSE = PixelDef("0xC32607", Position.C, AspectRatio.U, "BatteryRefill.QUICK_USE_CLOSE", {
    Resolution.FHD: [1600, 320, Offset.NONE],
    Resolution.QHD: [2150, 428, Offset.NONE, "0xC22305"],
})
QUICK_USE_TITLE = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.QUICK_USE_TITLE", {
    Resolution.FHD: [1112, 435, 1600, 470, Offset.NONE],
    Resolution.QHD: [1495, 578, 2150, 628, Offset.NONE],
})
# label and value together: Windows OCR reads nothing from the value pill alone ("2", "79")
QUANTITY = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.QUANTITY", {
    Resolution.FHD: [1078, 608, 1423, 642, Offset.NONE],
    Resolution.QHD: [1450, 808, 1912, 857, Offset.NONE],
})
QUANTITY_FIELD = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.QUANTITY_FIELD", {
    Resolution.FHD: [1331, 625, Offset.NONE],
    Resolution.QHD: [1789, 833, Offset.NONE],
})
QUICK_USE_CONFIRM = PixelDef("", Position.C, AspectRatio.U, "BatteryRefill.QUICK_USE_CONFIRM", {
    Resolution.FHD: [1276, 750, Offset.NONE],
    Resolution.QHD: [1715, 1000, Offset.NONE],
})

SLOTS = {"bbc": BBC_SLOT, "eb": EB_SLOT}
# what the restore subtitle and the Quick Use title say for each item
SUBTITLE_WORDS = {"bbc": "ocr.refill_subtitle_bbc", "eb": "ocr.refill_subtitle_eb"}
TITLE_WORDS = {"bbc": "ocr.refill_title_bbc", "eb": "ocr.refill_title_eb"}
QUANTITY_DIGITS = 4  # BBC tops out at 2400

# restore results, the values CheckRestoreBatteryScreen always returned
RESTORED = 1
CANCELLED = 2

CANCEL_RETRY_MS = 1000


def ReadText(area: PixelDef, pattern: str = "", language: str = "") -> str:
    """OCR of a PixelDef area, "" when nothing was read."""
    rect = area.Get()
    if not rect:
        return ""
    c1 = rect.GetTopLeftCoords()
    c2 = rect.GetBottomRightCoords()
    result = LibOCR.Scan(c1[0], c1[1], c2[0] - c1[0], c2[1] - c1[1], pattern, language=language)
    return result.text if result else ""


def ReadNumber(area: PixelDef) -> int | None:
    match = re.search(r"\d+", ReadText(area, r"\d"))
    return int(match.group(0)) if match else None


def ReadQuantity() -> int | None:
    """The Quick Use quantity, only when read next to its "Quantity" label."""
    label = re.escape(Locale.GameText("ocr.refill_quantity"))
    match = re.search(label + r"\D*(\d+)", ReadText(QUANTITY, r"\d"), re.IGNORECASE)
    return int(match.group(1)) if match else None


def Holds(text: str, textId: str) -> bool:
    return LibOCR.NormalizeName(Locale.GameText(textId)) in LibOCR.NormalizeName(text)


def IsBbcSlotMissing(timeout: int = 50) -> bool:
    return bool(EB_RIM_NO_BBC.Wait(timeout) and POLYCHROME_RIM_NO_BBC.Wait(timeout))


def Cancel(reason: str) -> int:
    Logger.Log(f"Battery refill: {reason}. Cancelling the restore.", LogLevel.WARN)
    # a click that lands while the dialog slides in does nothing
    ClickWhile(RESTORE_CANCEL, RESTORE_CONFIRM, clickDelay=300, retryMs=CANCEL_RETRY_MS)
    Sleep(800)
    return CANCELLED


def CloseQuickUse(reason: str) -> int:
    Logger.Log(f"Battery refill: {reason}. Closing Quick Use.", LogLevel.WARN)
    Click(QUICK_USE_CLOSE, 300)
    Sleep(800)
    return CANCELLED


def Restore() -> int:
    """Run on the restore dialog: spends the next item of the run's budget, or cancels."""
    budget = State.GetInstance().GetRefillBudget()
    if budget.IsEmpty():
        return Cancel("no refill planned for this run")

    bbcSlotMissing = IsBbcSlotMissing()
    ownedBbc = 0 if bbcSlotMissing else ReadNumber(BBC_OWNED)
    ownedEb = ReadNumber(EB_OWNED_NO_BBC if bbcSlotMissing else EB_OWNED)
    Logger.Log(f"Battery refill: owned BBC={ownedBbc} EB={ownedEb}, {budget}", LogLevel.INFO)
    # an unread count is not proof of none: the Quick Use title has the stock again
    item = budget.NextItem(1 if (ownedBbc is None) else ownedBbc, 1 if (ownedEb is None) else ownedEb)
    if item == "":
        return Cancel("the refill budget or the stock ran out")

    Click(EB_SLOT_NO_BBC if bbcSlotMissing else SLOTS[item], 300)
    Sleep(400)
    subtitle = ReadText(SUBTITLE, language=Locale.OcrLanguage())
    if (not Holds(subtitle, SUBTITLE_WORDS[item])) or Holds(subtitle, "ocr.polychrome"):
        return Cancel(f"the selected slot reads '{subtitle}', not {item}")

    DryRun.End(f"spend {item} on a battery refill", RESTORE_CONFIRM)
    Click(RESTORE_CONFIRM, 300)
    if not QUICK_USE_CLOSE.Wait(3000):
        Logger.Log("Battery refill: Quick Use did not open.", LogLevel.ERROR)
        return CANCELLED
    return QuickUse(item, budget)


def QuickUse(item: str, budget) -> int:
    title = ReadText(QUICK_USE_TITLE, language=Locale.OcrLanguage())
    if (not Holds(title, TITLE_WORDS[item])) or Holds(title, "ocr.polychrome"):
        return CloseQuickUse(f"Quick Use is for '{title}', not {item}")

    proposed = ReadQuantity()
    if proposed is None:
        return CloseQuickUse("the quantity could not be read")
    use = budget.Take(item, proposed)
    if use != proposed:
        TypeQuantity(use)
        if ReadQuantity() != use:
            budget.Refund(item, use)
            return CloseQuickUse(f"the quantity did not take {use}")

    Logger.Log(f"Battery refill: using {use} {item} (the game proposed {proposed}), left {budget}", LogLevel.WARN)
    GlobalReport.CombatBatteryRestored()
    Click(QUICK_USE_CONFIRM, 500)
    # the same spot again dismisses the reward screen the restore shows, as the AHK did; then
    # back on the screen that asked (results or stage), where the caller clicks again
    Click(QUICK_USE_CONFIRM, 1000)
    return RESTORED


def TypeQuantity(count: int) -> None:
    Click(QUANTITY_FIELD, 200)
    Sleep(200)
    SendKey("End")
    for _ in range(QUANTITY_DIGITS):
        SendKey("Backspace")
    for digit in str(count):
        SendKey(digit)
    SendKey("Enter")
    Sleep(300)
