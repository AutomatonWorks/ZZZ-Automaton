from automaton_commons.gui.menus.MacroMenuCore import MacroMenuCore
from automaton_commons.gui.menus.StageSelectCore import PresetSkipReady
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.Constants import InventoryTab
from zzz_automaton.utils.config.GameIni import GameIni
from zzz_automaton.utils.locks.Lock import Lock

SHORT_NAMES = {Team.DPS.YSG.name: "YSG"}


def _Dailies():
    from zzz_automaton.dailies.Dailies import Dailies
    return Dailies.DoDailies()


def _Mail():
    from zzz_automaton.dailies.Mail import Mail
    return Mail.ClaimAllMail()


def _BattlePass():
    from zzz_automaton.dailies.BattlePass import BattlePass
    return BattlePass.Claim()


def _Temple():
    from zzz_automaton.dailies.Waifei import Waifei
    return Waifei.ManageTemple()


def _CleanInventory(tab):
    from zzz_automaton.ui_navigation.Bag import Bag
    return Bag.CleanInventory(tab)


def _HollowZero():
    from zzz_automaton.hollow_zero.HollowZero import HollowZero
    return HollowZero.Run()


def _Outposts():
    from zzz_automaton.suites.OutpostSuite import OutpostSuite
    return OutpostSuite.Run()


def _Battle(teamID: int):
    return Battle.DoBattle(teamID)


def _TeamPortraits(teamID: int) -> list[str]:
    charOrder = BattleMaster.GetCallbacksFor(teamID)["charOrder"]
    return [agent["image"] for agent in BattleMaster.TeamAgents(charOrder)]


# In squad order like the portraits, which can change with the mindscape
def _TeamTooltip(teamID: int) -> str:
    charOrder = BattleMaster.GetCallbacksFor(teamID)["charOrder"]
    return " - ".join(SHORT_NAMES.get(char.name, char.name) for char in charOrder)


# A combat button shows only its team's portraits; the label stays for the overlay and Ultra
def _TeamButton(id_: str, label: str, teamID: int) -> dict:
    return {"id": id_, "label": label, "run": lambda: _Battle(teamID),
            "visible": lambda: BattleMaster.IsTeamEnabled(teamID),
            "portraits": lambda: _TeamPortraits(teamID), "tooltip": lambda: _TeamTooltip(teamID)}


def _Suites():
    from zzz_automaton.suites.MacroSuites import MacroSuites
    return MacroSuites


class MacroMenu(MacroMenuCore):
    PresetRow = True

    # Item fields are described in MacroMenuCore.
    @classmethod
    def Sections(cls) -> list[dict]:
        return [
            {"title": "Individual macros", "cols": 3, "rows": [4, 3, 3], "items": [
                {"id": "do_errands", "label": "Do Errands", "run": _Dailies},
                {"id": "claim_mail", "label": "Claim Mail", "run": _Mail},
                {"id": "claim_bp", "label": "Claim BP", "run": _BattlePass},
                {"id": "do_temple", "label": "Do Temple", "run": _Temple, "visible": GameIni.IsDailiesAreaWaifei},
                {"id": "farm_mats", "label": "Farm Mats", "run": lambda: _Suites().FarmMats(), "gui": True,
                 "stagePicker": "combat"},
                {"id": "recycle_w_engines", "label": "Recycle W-Engines", "run": lambda: _CleanInventory(InventoryTab.WENGINES)},
                {"id": "dismantle_discs", "label": "Dismantle Discs", "run": lambda: _CleanInventory(InventoryTab.DISCS)},
                {"id": "do_hollow_zero", "label": "Do Hollow Zero", "run": _HollowZero},
                {"id": "do_outposts", "label": "Do Outposts", "run": _Outposts},
                {"id": "enter_vr_training", "label": "Enter VR Training", "run": lambda: _Suites().EnterVrTraining()},
            ]},
            {"title": "Combination macros", "cols": 4, "items": [
                {"id": "do_dailies", "label": "Do dailies", "run": lambda: _Suites().DoDailies(), "lock": Lock.DAILIES},
                {"id": "do_dailies_energy", "label": "Do dailies and battery", "run": lambda: _Suites().DoDailiesEnergy(),
                 "menuRun": lambda: _Suites().DoDailiesEnergyPreset() if PresetSkipReady() else _Suites().DoDailiesEnergy(),
                 "gui": True, "stagePicker": "interactive"},
                {"id": "do_everything", "label": "Do everything", "run": lambda: _Suites().DoEverything(),
                 "menuRun": lambda: _Suites().DoEverything(PresetSkipReady()), "gui": True,
                 "stagePicker": "interactive"},
                {"id": "clean_inventory", "label": "Clean Inventory", "run": lambda: _CleanInventory(InventoryTab.ALL)},
            ]},
            {"title": "Combat team", "cols": 4, "balance": True, "items": [
                _TeamButton("miyabi_yuzuha_astra", "Miyabi-Yuzuha-Astra", Team.MIYABI),
                _TeamButton("ysg_lucia_zhao", "YSG-Lucia-Zhao", Team.YSG),
                _TeamButton("ysg_zhao_sunna", "YSG-Zhao-Sunna", Team.YSG2),
                _TeamButton("remielle_phoenix_velina", "Remielle-Phoenix-Velina", Team.REMIELLE),
            ]},
        ]
