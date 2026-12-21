from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.i18n.Locale import Locale
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from zzz_automaton.Constants import PURSUIT_OF_THE_DEPTHS_COST
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.utils.battery.RefillPlan import ETHER_BATTERY_CHARGE, RefillBudget

# The refill modal: shown when the battery picked is more than the OCR read (or the read failed).
# The GUI plans the default split (Energy.PlanRefill: backup charge first, then ether batteries,
# like the game's Quick Use) and the user can change it; the answer becomes the run's RefillBudget.
# Item art: the game's own icons, from zzz.nanoka.cc.


def AskRefill(roundBattery) -> bool:
    """False when the user backed out (the picker shows again). `roundBattery` rounds a target
    changed in the modal to whole runs."""
    gameState = State.GetInstance()
    target = int(gameState.GetBattery())
    detected = gameState.GetDetectedBattery()
    ownedBbc, ownedEb = gameState.GetOwnedStock()
    if (detected is not None) and (target <= detected):
        return True

    reply = GuiBridge.RequestWhileShown("show_refill", {
        "title": Locale.Get("gui.refill.title"),
        "subtitle": StageLine(),
        "energyLabel": Locale.Get("gui.refill.battery"),
        "energyIcon": ImageLoader.Get("refill/BatteryCharge.png"),
        "onHand": detected,
        "target": target,
        "runCost": RunCost(target),
        "items": [
            {"key": "bbc", "label": Locale.Get("gui.refill.bbc"), "unit": 1, "owned": ownedBbc,
             "icon": ImageLoader.Get("refill/BackupBatteryCharge.png")},
            {"key": "eb", "label": Locale.Get("gui.refill.eb"), "unit": ETHER_BATTERY_CHARGE, "owned": ownedEb,
             "icon": ImageLoader.Get("refill/EtherBattery.png")},
        ],
        "strings": GuiBridge.Strings(),
    })
    if (reply == "") or (int(reply.get("ok", 0)) == 0):
        return False

    amounts = reply.get("amounts", {})
    budget = RefillBudget(amounts.get("bbc", 0), amounts.get("eb", 0))
    gameState.SetRefillBudget(budget)
    # the modal only lets Start through when the budget reaches the target, which it may have changed
    chosen = int(reply.get("target", target))
    if chosen != target:
        rounded = roundBattery(chosen)
        Logger.Log(f"Refill target changed from {target} to {chosen}: the run spends {rounded}", LogLevel.INFO)
        gameState.SetBattery(rounded)
    return True


def StageLine() -> str:
    gameState = State.GetInstance()
    typeID = gameState.GetStageTypeID()
    stageName = StageDatabase.GetInstance().GetNameByID(typeID, gameState.GetStageID())
    return f"{stageName}, {StageTypeDatabase.GetInstance().GetNameByID(typeID)}"


def RunCost(target: int) -> int:
    """Battery of the biggest run the amount splits into, 0 when it splits into none."""
    gameState = State.GetInstance()
    if gameState.GetStageTypeID() == StageType.NOTORIOUS_HUNT:
        return PURSUIT_OF_THE_DEPTHS_COST if (target > 0) else 0
    runs = StageDatabase.GetInstance().SplitEnergy(target, gameState.GetStageTypeID(), gameState.GetStageID())
    return max(runs, default=0)
