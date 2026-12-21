"""AccountDetails: what the account selector shows under each ZZZ account: its dailies area and preset stage."""

from automaton_commons.i18n.Locale import Locale
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from zzz_automaton.types.DailiesArea import DailiesArea
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageTypeDatabase
from zzz_automaton.utils.config.GameIni import GameIni


def AccountDetails(slot: int) -> dict:
    area = GameIni.ValidateDailiesArea(AccountSettings.Read("DailiesArea", DailiesArea.SIXTH_STREET, slot))
    details = {"lines": [[Locale.Get("account_selector.dailies"), Locale.Get(DailiesArea.AREAS[area])]],
               "image": "", "caption": []}
    typeID = int(AccountSettings.Read("PresetModeStageTypeID", 0, slot) or 0)
    stageID = int(AccountSettings.Read("PresetModeStageID", 0, slot) or 0)
    if (typeID == 0) or (stageID == 0):
        return details
    # a stage dropped from the database must not keep the selector from opening
    try:
        stageDB = StageDatabase.GetInstance()
        details["image"] = ImageLoader.Get(stageDB.GetImageByIDs(typeID, stageID) + ".png")
        details["caption"] = [StageTypeDatabase.GetInstance().GetNameByID(typeID),
                              stageDB.GetDisplayNameByID(typeID, stageID)]
    except Exception as error:
        Logger.Log(f"Account {slot}: preset stage {typeID}/{stageID} not shown: {error}", LogLevel.WARN)
    return details
