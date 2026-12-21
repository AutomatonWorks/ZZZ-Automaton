from automaton_commons.gui.ConfigPayloadCore import ConfigBlockCore, StageTablesJson
from automaton_commons.utils.diagnostics.PerfTimer import PerfTimer
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.gui import GameConf
from zzz_automaton.types.DailiesArea import DailiesArea
from zzz_automaton.utils.calendar.Bounty import Bounty

# ConfigPayload: the shared config block for show_launch/show_macro.

def ConfigBlock() -> dict:
    from zzz_automaton.gui.StageSelectLogic import StageSelectHooks

    perf = PerfTimer("ConfigBlock")
    tables = StageTablesJson()
    perf.Lap("stage tables")
    placeholder = ""
    try:
        placeholder = ImageLoader.Get(StageSelectHooks.PlaceholderImage())
    except RuntimeError:
        pass
    perf.Lap("placeholder image")
    dailiesAreas = _ConfigDailiesAreasJson()
    perf.Lap("choices")
    activeBounties = Bounty.ActiveMultipliers()
    badges = Bounty.BadgesJson(activeBounties)
    presetBadge = Bounty.Badge(Bounty.MaxMultiplier(activeBounties))
    perf.Lap("badges")
    teams = StageTeams.PayloadJson()
    perf.Lap("stage teams")

    extras = {
        "dailies_areas": dailiesAreas,
        "dailies_default": GameConf.DAILIES_AREA_DEFAULT,
        "types": tables["types"],
        "stages": tables["stages"],
        "badges": badges,
        "preset_badge": presetBadge,
        "placeholder": placeholder,
        "stage_teams": teams,
    }
    block = ConfigBlockCore("ZZZ-Automaton", extras, True)
    perf.Lap("shared keys and assemble")
    perf.Done()
    return block


def _ConfigDailiesAreasJson() -> list[list]:
    return [[pair[0], pair[1]] for pair in DailiesArea.Choices()]


# The account form with the choices the config block sends, for the settings the manager may change.
def AccountForm(strings: dict | None) -> list:
    return GameConf.AccountSchema(_ConfigDailiesAreasJson(), GameConf.DAILIES_AREA_DEFAULT, strings=strings)
