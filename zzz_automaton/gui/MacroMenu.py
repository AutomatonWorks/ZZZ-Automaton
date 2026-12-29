from automaton_commons.gui.menus.MacroMenuCore import MacroMenuCore
from automaton_commons.gui.menus.StageSelectCore import PresetSkipReady
from automaton_commons.i18n.Locale import Locale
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
            {"title": Locale.Get("macro_menu.individual"), "cols": 3, "rows": [4, 3, 3], "items": [
                {"id": "do_errands", "label": Locale.Get("macro.do_errands"), "run": _Dailies},
                {"id": "claim_mail", "label": Locale.Get("macro.claim_mail"), "run": _Mail},
                {"id": "claim_bp", "label": Locale.Get("macro.claim_bp"), "run": _BattlePass},
                {"id": "do_temple", "label": Locale.Get("macro.do_temple"), "run": _Temple, "visible": GameIni.IsDailiesAreaWaifei},
                {"id": "farm_mats", "label": Locale.Get("macro.farm_mats"), "run": lambda: _Suites().FarmMats(), "gui": True,
                 "stagePicker": "combat"},
                {"id": "recycle_w_engines", "label": Locale.Get("macro.recycle_w_engines"), "run": lambda: _CleanInventory(InventoryTab.WENGINES)},
                {"id": "dismantle_discs", "label": Locale.Get("macro.dismantle_discs"), "run": lambda: _CleanInventory(InventoryTab.DISCS)},
                {"id": "do_hollow_zero", "label": Locale.Get("macro.do_hollow_zero"), "run": _HollowZero},
                {"id": "do_outposts", "label": Locale.Get("macro.do_outposts"), "run": _Outposts},
                {"id": "enter_vr_training", "label": Locale.Get("macro.enter_vr_training"), "run": lambda: _Suites().EnterVrTraining()},
            ]},
            {"title": Locale.Get("macro_menu.combination"), "cols": 4, "items": [
                {"id": "do_dailies", "label": Locale.Get("macro.do_dailies"), "run": lambda: _Suites().DoDailies(), "lock": Lock.DAILIES},
                {"id": "do_dailies_energy", "label": Locale.Get("macro.do_dailies_energy"), "run": lambda: _Suites().DoDailiesEnergy(),
                 "menuRun": lambda: _Suites().DoDailiesEnergyPreset() if PresetSkipReady() else _Suites().DoDailiesEnergy(),
                 "gui": True, "stagePicker": "interactive"},
                {"id": "do_everything", "label": Locale.Get("macro.do_everything"), "run": lambda: _Suites().DoEverything(),
                 "menuRun": lambda: _Suites().DoEverything(PresetSkipReady()), "gui": True,
                 "stagePicker": "interactive"},
                {"id": "clean_inventory", "label": Locale.Get("macro.clean_inventory"), "run": lambda: _CleanInventory(InventoryTab.ALL)},
            ]},
            {"title": Locale.Get("macro_menu.combat_team"), "cols": 4, "balance": True, "items": [
                _TeamButton("miyabi_yuzuha_astra", "Miyabi-Yuzuha-Astra", Team.MIYABI),
                _TeamButton("ysg_lucia_zhao", "YSG-Lucia-Zhao", Team.YSG),
                _TeamButton("ysg_zhao_sunna", "YSG-Zhao-Sunna", Team.YSG2),
                _TeamButton("remielle_phoenix_velina", "Remielle-Phoenix-Velina", Team.REMIELLE),
            ]},
        ]
