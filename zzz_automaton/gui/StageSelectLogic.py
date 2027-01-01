from itertools import groupby

from automaton_commons.gui.GuiBridge import GuiBridge
from automaton_commons.gui.menus.StageSelectCore import SaveState, StageSelectHooksCore
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import ActivateGame
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.calendar.Reminder import Reminder
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from yorha import TargetError
from zzz_automaton.Constants import PURSUIT_OF_THE_DEPTHS_COST, BatteryDefaults, Coffee
from zzz_automaton.gui.RefillModal import AskRefill
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.utils.battery.RefillPlan import RefillBudget
from zzz_automaton.utils.config.GameIni import GameIni
from zzz_automaton.utils.locks.Lock import Lock


def _IsInteger(value) -> bool:
    """AHK IsInteger: an int, or a string that reads as one."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    try:
        int(str(value).strip())
    except ValueError:
        return False
    return True


# StageSelect: battery math and the ZZZ hooks of the shared picker flow in StageSelectCore.

class StageSelectHooks(StageSelectHooksCore):
    # The pick the manager sent with this run, taken from RemoteRuns once and kept until RunRemotePick uses it.
    remotePick: dict | None = None

    @staticmethod
    def EnergyLabel() -> str:
        return "Battery"

    @classmethod
    def HasRemotePick(cls) -> bool:
        if cls.remotePick is None:
            cls.remotePick = RemoteRuns.TakePick()
        return cls.remotePick is not None

    @classmethod
    def RunRemotePick(cls) -> bool:
        pick = cls.remotePick
        cls.remotePick = None
        return RunRemoteStageSelect(pick)

    @staticmethod
    def BeforePick(preset: bool) -> None:
        Reminder.ShowReminders()

    # drawn in the theme's colours by the GUI
    @staticmethod
    def PlaceholderImage() -> str:
        return "logo.svg"

    @staticmethod
    def DefaultAmount(typeID):
        return StageDatabase.GetInstance().GetDefaultEnergy(typeID)

    # Coffee slot state: no coffee outside InteractiveAuto, an interactive checkbox while the dailies lock is still open (coffee unclaimed), else a "claimed" notice.
    # The GUI draws it as the bonus toggle (espresso on, special off) and computes the live preview from these scalars; the chosen espresso flag comes back in the reply.
    @staticmethod
    def BonusJson() -> dict:
        gameState = State.GetInstance()
        if not gameState.IsInteractiveAuto():
            coffeeState = "none"
        elif Lock.IsUnlocked(Lock.DAILIES):
            coffeeState = "choose"
        else:
            coffeeState = "claimed"
        accountCoffee = GameIni.ValidateCoffee(AccountSettings.Read("coffee", Coffee.SPECIAL))
        return {"state": coffeeState, "checked": 1 if (accountCoffee == Coffee.ESPRESSO) else 0,
                "on": Coffee.ESPRESSO, "off": Coffee.SPECIAL}

    # The coffee checkbox choice rides back in the reply as the bonus toggle;
    # ProcessSelection still owns the Area Patrol override and the
    # authoritative battery math.
    @staticmethod
    def OnPicked(reply: dict) -> None:
        bonus = GuiBridge.JsonNum(reply, "bonus")
        State.GetInstance().SetEspresso((0 if (bonus == "") else bonus) != 0)

        # The picker can also change max cards per run. It is an account setting,
        # which is exactly where ProcessSelection reads it from.
        cards = GuiBridge.JsonNum(reply, "maxUnits")
        if cards != "":
            AccountSettings.Write(IniValidator.ValidateNumberOption(cards, StageDatabase.GetInstance().UnitsCap, 1),
                                  "max_cards_per_run")

    # Apply the picked selection: set state, do the battery rounding + per-run breakdown, then show the confirmation.
    # Returns true on OK, false on Cancel.
    # Battery is restored to the pre-coffee value before returning (the breakdown already captured the boost).
    @staticmethod
    def ProcessSelection(typeID, stageID, amount, preview: bool = True) -> bool:
        gameState = State.GetInstance()

        Logger.Log("----> ProcessStageSelection Start", LogLevel.DEBUG)

        gameState.SetStageTypeID(typeID)
        gameState.SetStageID(stageID)
        gameState.SetRefillBudget(RefillBudget())

        if typeID != StageType.NOTORIOUS_HUNT:
            gameState.SetBattery(RoundBattery(amount))
            # the remote pick (preview off) never refills: Ultra cannot see the stock
            if preview and not AskRefill(RoundBattery):
                Logger.Log("<---- ProcessStageSelection End (refill cancelled)", LogLevel.DEBUG)
                return False
        else:
            runs = ClampNotoriousRuns(amount)
            gameState.SetNotoriousRuns(runs)
            if preview and not AskPursuitRefill(runs):
                Logger.Log("<---- ProcessStageSelection End (refill cancelled)", LogLevel.DEBUG)
                return False

        originalBattery = gameState.GetBattery()
        if typeID != StageType.NOTORIOUS_HUNT:
            # Area Patrol forces espresso off (the old CoffeeCheckboxDefaults rule).
            if gameState.IsInteractiveAuto() and Lock.IsUnlocked(Lock.DAILIES) and (typeID == StageType.AREA_PATROL):
                gameState.SetEspresso(False)
            ApplyCoffeeBattery()
            updatedBattery = gameState.GetBattery()
            gameState.SetBatteryRuns(StageDatabase.GetInstance().SplitEnergy(updatedBattery, typeID, stageID))

        if preview and (not ShowConfirmMsgBox(originalBattery)):
            gameState.SetBattery(originalBattery)
            SaveState()
            Logger.Log("<---- ProcessStageSelection End (cancelled)", LogLevel.DEBUG)
            return False

        Logger.Log(gameState.ToString(), LogLevel.DEBUG)
        gameState.SetBattery(originalBattery)
        SaveState()
        Logger.Log("<---- ProcessStageSelection End (confirmed)", LogLevel.DEBUG)
        return True

    # Coffee is not asked for either: the account's own coffee setting is copied
    # into PresetModeCoffee so DoDailiesEnergyPreset's own override writes back the
    # same value it found.
    @staticmethod
    def OnPresetSaved() -> None:
        AccountSettings.Write(GameIni.ValidateCoffee(AccountSettings.Read("coffee", Coffee.SPECIAL)), "PresetModeCoffee")


def RunRemoteStageSelect(pick: dict) -> bool:
    remoteTypeId = pick.get("typeId", 1)
    remoteStageId = pick.get("stageId", 1)
    remoteAmount = pick.get("amount", BatteryDefaults.AMOUNT)
    espresso = pick.get("espresso", 0)

    typeID = IniValidator.ValidateSavedStageType(remoteTypeId)
    stageID = IniValidator.ValidateSavedStage(remoteStageId, typeID)
    amount = GameIni.ValidateSavedBattery(remoteAmount)

    Logger.Log(f"----> RunRemoteStageSelect Start (typeId={typeID}, stageId={stageID}"
               f", amount={amount}, espresso={espresso})", LogLevel.INFO)

    State.GetInstance().SetEspresso(espresso != 0)
    isPicked = StageSelectHooks.ProcessSelection(typeID, stageID, amount, False)
    try:
        ActivateGame()
    except TargetError:
        pass
    Logger.Log("<---- RunRemoteStageSelect End", LogLevel.DEBUG)
    return isPicked


# Notorious Hunt plans every run as a Pursuit of the Depths run: free weekly attempts left just
# leave part of the budget unspent, since the restore dialog only shows when the battery falls short.
# The picker's battery is put back afterwards so the NH plan never becomes the saved battery.
def AskPursuitRefill(runs) -> bool:
    gameState = State.GetInstance()
    pickerBattery = gameState.GetBattery()
    gameState.SetBattery((runs * PURSUIT_OF_THE_DEPTHS_COST) if (runs != "") else 0)
    try:
        return AskRefill(lambda chosen: chosen)
    finally:
        gameState.SetBattery(pickerBattery)


# The coffee battery boost in InteractiveAuto: espresso adds 60, special adds 80.
# The espresso flag is the one the user ticked in the coffee checkbox, set from the reply in RunStageSelect (Area Patrol forces it off in ProcessSelection).
def ApplyCoffeeBattery() -> None:
    gameState = State.GetInstance()

    if gameState.IsInteractiveAuto() and Lock.IsUnlocked(Lock.DAILIES):
        battery = gameState.GetBattery()
        if not _IsInteger(battery):
            return
        addValue = Coffee.ESPRESSO if gameState.IsEspresso() else Coffee.SPECIAL
        gameState.SetBattery(int(battery) + addValue)


# Build the summary rows and show the OK/Cancel confirmation (GuiBridge.confirm).
# Returns true on OK, false on Cancel.
def ShowConfirmMsgBox(originalBattery) -> bool:
    gameState = State.GetInstance()
    stageTypeDB = StageTypeDatabase.GetInstance()
    stageDB = StageDatabase.GetInstance()

    stageTypeID = gameState.GetStageTypeID()
    stageID = gameState.GetStageID()

    stageTypeName = stageTypeDB.GetNameByID(stageTypeID)
    stageName = stageDB.GetNameByID(stageTypeID, stageID)
    battery = gameState.GetBattery()
    batteryRuns = gameState.GetBatteryRuns()
    isInteractiveAuto = gameState.IsInteractiveAuto()
    isEspresso = gameState.IsEspresso()
    nhruns = gameState.GetNotoriousRuns()

    # Sent as FIELDS, not as one tab-padded string: the GUI lays out the rows
    # (and shows the stage art) so nothing depends on a monospace font to line up.
    rows = []

    def AddRow(label: str, value) -> None:
        rows.append({"label": label, "value": str(value)})

    if stageTypeID == StageType.NOTORIOUS_HUNT:
        AddRow(Locale.Get("gui.stage_select.runs"), nhruns)
    else:
        if isInteractiveAuto:
            AddRow(Locale.Get("stage_confirm.full_auto"), Locale.Get("stage_confirm.enabled"))
            if Lock.IsUnlocked(Lock.DAILIES):
                AddRow(Locale.Get("stage_confirm.coffee"), f"{Locale.Get('coffee.espresso')} (+{Coffee.ESPRESSO})" if isEspresso
                       else f"{Locale.Get('coffee.special')} (+{Coffee.SPECIAL})")
                AddRow(Locale.Get("gui.stage_select.energy"), f"{originalBattery} -> {battery}")
            else:
                AddRow(Locale.Get("gui.stage_select.energy"), battery)
        else:
            AddRow(Locale.Get("gui.stage_select.energy"), battery)
        # same wording as the picker's own Runs line, so the confirm reads as
        # the same fact rather than a second format
        runsList = ", ".join(f"{len(list(equalRuns))}\N{NO-BREAK SPACE}x\N{NO-BREAK SPACE}{run}"
                             for run, equalRuns in groupby(batteryRuns))
        AddRow(Locale.Get("gui.stage_select.runs"), f"{len(batteryRuns)} ({runsList})")

    image = ""
    try:
        image = ImageLoader.Get(stageDB.GetImageByIDs(stageTypeID, stageID) + ".png")
    except RuntimeError:
        pass

    details = {"image": image, "heading": stageName, "subheading": stageTypeName, "rows": rows}
    return GuiBridge.Confirm("", "", 0, "", details)


# =======================================
# Validation
# =======================================

def ClampNotoriousRuns(amount):
    if not _IsInteger(amount):
        return ""
    return int(min(9, max(1, int(amount))))


def RoundBattery(amount):
    gameState = State.GetInstance()
    stageTypeDB = StageTypeDatabase.GetInstance()
    stageDB = StageDatabase.GetInstance()

    Logger.Log("================================================", LogLevel.DEBUG)
    Logger.Log("==== ROUND BATTERY =============================", LogLevel.DEBUG)
    if not _IsInteger(amount):
        return ""
    amount = int(amount)
    stageTypeID = gameState.GetStageTypeID()
    stageID = gameState.GetStageID()
    Logger.Log(f"stageTypeID: {stageTypeID}", LogLevel.DEBUG)
    Logger.Log(f"stageTypeName: {stageTypeDB.GetNameByID(stageTypeID)}", LogLevel.DEBUG)
    Logger.Log(f"stageID: {stageID}", LogLevel.DEBUG)
    Logger.Log(f"stageName: {stageDB.GetNameByID(stageTypeID, stageID)}", LogLevel.DEBUG)
    Logger.Log(f"amount: {amount}", LogLevel.DEBUG)
    Logger.Log(f"IsInteractiveAuto: {int(gameState.IsInteractiveAuto())}", LogLevel.DEBUG)
    Logger.Log(f"isDailiesLocked: {int(Lock.IsLocked(Lock.DAILIES))}", LogLevel.DEBUG)
    Logger.Log(f"isEspresso: {int(gameState.IsEspresso())}", LogLevel.DEBUG)

    coffeeBonus = 0
    if Lock.CanRunWithDailies():
        # At 0 battery + coffee you can do 1 run
        coffeeBonus = Coffee.ESPRESSO if gameState.IsEspresso() else Coffee.SPECIAL
    batt = stageDB.RoundEnergy(amount, stageTypeID, coffeeBonus)
    Logger.Log(f"Rounded battery: {batt}", LogLevel.DEBUG)
    Logger.Log("================================================", LogLevel.DEBUG)
    return int(batt)
