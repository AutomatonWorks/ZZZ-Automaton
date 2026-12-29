from automaton_commons.gui.menus.StageSelectCore import PresetStageIDs
from automaton_commons.i18n.Locale import Locale
from automaton_commons.types.LaunchOptionCore import LaunchOptionCore
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.utils.locks.Lock import Lock


def _Label(key: str):
    return lambda: Locale.Get(f"launch_mode.{key}.label")


def _Tip(key: str):
    return lambda: Locale.Get(f"launch_mode.{key}.tip")


# The tip of a mode that farms the preset stage
def _StageTip(key: str):
    return lambda: Locale.Get(f"launch_mode.{key}.tip") + "\n" + Locale.Get(
        "launch_mode.auto_farm_stage").replace("{name}", LaunchOption.SelectedPresetStage())


# ==============================================
# LaunchOption: the launch modes plus their display labels and hover help.
#
# Single source of truth, shared by the Launch GUI (button grid) and the
# config editor (launchMode dropdown), so both always show the same names.
# ==============================================
class LaunchOption(LaunchOptionCore):
    LAUNCH = "open_game"
    LAUNCH_LOGIN = "log_in"
    DAILIES = "dailies"
    DAILIES_ENERGY = "dailies_energy"
    OUTPOST = "outposts"
    HOLLOW_ZERO = "hollow_zero"
    EVERYTHING = "everything"
    EVERYTHING_ALL = "everything_all"

    # key -> {label, tip, ...}, fields described in LaunchOptionCore. Order here is the launch menu order.
    BUTTONS = {
        LAUNCH: {"endsInGame": True, "label": _Label(LAUNCH),
            "tip": _Tip(LAUNCH)},
        LAUNCH_LOGIN: {"endsInGame": True, "label": _Label(LAUNCH_LOGIN),
            "tip": _Tip(LAUNCH_LOGIN)},
        DAILIES: {"label": _Label(DAILIES), "lock": Lock.DAILIES,
            "tip": _Tip(DAILIES)},
        DAILIES_ENERGY: {"needsStage": True, "label": _Label(DAILIES_ENERGY), "tip": _StageTip(DAILIES_ENERGY)},
        OUTPOST: {"label": _Label(OUTPOST), "lock": Lock.OUTPOSTS, "lockSetting": "OutpostLockWeekly",
            "tip": _Tip(OUTPOST)},
        HOLLOW_ZERO: {"label": _Label(HOLLOW_ZERO), "lock": Lock.HOLLOW_ZERO,
            "tip": _Tip(HOLLOW_ZERO)},
        EVERYTHING: {"needsStage": True, "label": _Label(EVERYTHING), "tip": _StageTip(EVERYTHING)},
        EVERYTHING_ALL: {"needsGui": True, "label": _Label(EVERYTHING_ALL),
            "tip": _Tip(EVERYTHING_ALL)},
    }

    @staticmethod
    def SelectedPresetStage() -> str:
        ids = PresetStageIDs()
        if (ids[0] == 0) or (ids[1] == 0):
            return Locale.Get("launch_mode.stage_not_set")
        return StageDatabase.GetInstance().GetNameByID(ids[0], ids[1])
