"""ZZZ-Automaton's INI files: their layout, defaults and comments, and the only place
their defaults are defined. automaton_gui/inischema.py keeps every user's files
in step with this at startup. A file's version goes up only for a change that
needs migrations, which are listed under that version."""

from automaton_gui.config.Inischema import (
    DeleteKey,
    DeleteSection,
    IniData,
    IniFile,
    Key,
    MapValue,
    MoveKey,
    RenameKey,
    Section,
    SetKey,
)
from automaton_gui.config.SharedKeys import (
    SETUP_DONE_KEY,
    BackupKeys,
    ContextActionKeys,
    DevKeys,
    HoldClickKeys,
    LaunchDisplayKeys,
    ModsToggleKey,
    OverlayHotkeyKeys,
    OverlayKeys,
    QoLKeys,
    RemoteKeys,
    SetupKeys,
    TeamHoverKeys,
    XxmiKeys,
)

from zzz_automaton.types.DailiesArea import DailiesArea

TEAM_SLOT_KEYS = ("MiyabiTeam", "YsgTeam", "YsgTeam2", "RemielleTeam")


def EnableTeamsWithASlot(data: IniData) -> None:
    for section in data.Matching("Account*"):
        for slotKey in TEAM_SLOT_KEYS:
            slot = (data.Get(section, slotKey) or "0").strip()
            enabled = "1" if (slot.isdigit() and (int(slot) > 0)) else "0"
            data.AddIfMissing(section, slotKey + "Enabled", enabled)

CONF = IniFile(
    version=10,
    header="### DO NOT put comments after the value ###",
    sections=[
        Section("General", [
            Key("game_exe", "", r"""
                Full path to your ZZZ executable, picked in General settings > Game & launch."""),
            *XxmiKeys(),
            *LaunchDisplayKeys(),
            Key("dx12_support", 0, "Launch the game in DirectX 12 mode. Value: 1 or 0"),
            Key("log_level", "INFO", "Log levels available: VERBOSE, DEBUG, INFO, WARNING, ERROR, FATAL"),
            Key("language", "en", "Language of the app and of the game. Available: en, de"),
            Key("theme", "Win11Light", "GUI theme. Set from the Theme menu."),
            Key("launchMode", "launch_menu", r"""
                Choose the way the game is launched
                      launch_menu - Open the launch menu
                      open_game - Open the game
                      log_in - Log in
                      dailies - Do dailies
                      dailies_energy - Do dailies and battery
                      outposts - Do outpost
                      hollow_zero - Do HZ Withered Domain
                      everything - Do everything
                      everything_all - Do everything for all"""),
            Key("show_report", 1, "Show a report at the end of a macro to see what it has done"),
            *OverlayKeys(),
            *TeamHoverKeys(),
            Key("activeAccount", 0, "Which account the automaton runs as. Value: 0-9"),
            *RemoteKeys(),
            Key("localStageChosen", 0, "Set by the launch window for one run, the automaton clears it"),
            *SetupKeys(),
        ]),
        Section("EventReminders", [
            Key("pre_combat_reminder", 1, r"""
                A Reminder for various important Events, that will show up before you select a stage in the GUI.
                Event dates come from the published calendar, checked on startup."""),
        ]),
        Section("GameKeySettings", [
            Key("characters_key", "c"),
            Key("events_key", "F1"),
            Key("compendium_key", "F2"),
            Key("battlepass_key", "F3"),
            Key("bag_key", "b"),
            Key("inter_knot_key", "j"),
            Key("playback_speed_key", "t"),
            Key("interact_key", "f"),
            Key("switch_previous_key", "c"),
            Key("switch_next_key", "space"),
            Key("special_attack_key", "e"),
            Key("ultimate_key", "q"),
            ModsToggleKey(),
            Key("shortcut_wheel_key", "Tab"),
            Key("function_menu", "\\"),
        ]),
        Section("QoLKeys", QoLKeys()),
        Section("HotkeySettings", [
            r"""
                ### Macro keys ###""",
            Key("DoErrandsHK", "~Tab & 1"),
            Key("BattlePassHK", "~Tab & 2"),
            Key("MailHK", "~Tab & 3"),
            Key("CleanInventoryHK", "~Tab & 4"),
            Key("ExitGameHK", "~Tab & 5"),
            Key("RelogHK", "~Tab & 6"),
            Key("OutpostHK", "~Tab & 7"),
            Key("HandleContextHK", "~XButton1"),
            "### Account login keys ###",
            Key("Account0HK", "~NumpadIns"),
            Key("Account1HK", "~NumpadEnd"),
            Key("Account2HK", "~NumpadDown"),
            Key("Account3HK", "~NumpadPgDn"),
            Key("Account4HK", "~NumpadLeft"),
            Key("Account5HK", "~NumpadClear"),
            Key("Account6HK", "~NumpadRight"),
            Key("Account7HK", "~NumpadHome"),
            Key("Account8HK", "~NumpadUp"),
            Key("Account9HK", "~NumpadPgUp"),
            Key("AccountSelectorHK", "+Home"),
            r"""
                ### Combo macros ###
                FarmMats = the stage picker, then combat.
                DoDailies = "Errands + Mail + Battle Pass".
                DoDailiesEnergy = "DoDailies + FarmMats" via the stage picker.
                DoDailiesEnergyPreset = "DoDailies + FarmMats" on the saved stage, without the picker.""",
            Key("FarmMatsHK", "F5"),
            Key("DoDailiesHK", "F7"),
            Key("DoDailiesEnergyHK", "F8"),
            Key("DoDailiesEnergyPresetHK", "~Alt & F8"),
            r"""
                ### Macro menu ###
                Shows all macros in an menu
                Read [Help] within the menu for more information""",
            Key("MacroMenuHK", "Home"),
            r"""
                ### AHK Utility keys ###
                Suspend the script: Pause Key
                Reset the script to its initial status: Insert Key
                Kill the script execution: Del Key
                Show or hide the status overlay: End Key""",
            Key("PauseHK", "Pause"),
            Key("ReloadHK", "Insert"),
            Key("ExitHK", "Delete"),
            *OverlayHotkeyKeys(),
            *HoldClickKeys(),
            *ContextActionKeys(),
        ]),
        Section("Backups", BackupKeys()),
        Section("Dev", DevKeys()),
    ],
    migrations={
        # Hollow Zero took launch mode 6 and "Do everything" moved to 7; 420, the old
        # "ask every time", is now 0 like the launch menu dropdown offers
        1: [MapValue("General", "launchMode", {"6": "7", "420": "0"})],
        # the hold-to-click checkbox became a row with its own key
        2: [RenameKey("HotkeySettings", "XButton2AutoClick", "HoldClickEnabled")],
        # dev keys live in [Dev] now, and the Dev switch with them
        3: [
            MoveKey("HotkeySettings", "Dev", "Dev"),
            MoveKey("HotkeySettings", "ShowPixelHK", "Dev", "ShowPixel"),
            MoveKey("HotkeySettings", "ShowPixel", "Dev", "ShowPixel"),
            MoveKey("HotkeySettings", "TestFunctionHK", "Dev", "TestFunction"),
            MoveKey("HotkeySettings", "TestFunction", "Dev", "TestFunction"),
        ],
        # the macro menu and suspend hotkeys carry the HK suffix like the rest
        4: [
            RenameKey("HotkeySettings", "MacroMenu", "MacroMenuHK"),
        ],
        # the preset suite key carries the HK suffix the automaton reads, and the
        # Battle hotkey has no macro behind it
        5: [
            RenameKey("HotkeySettings", "PresetAutomaton", "PresetAutomatonHK"),
            DeleteKey("HotkeySettings", "BattleHK"),
        ],
        # the launch paths are named after the exe they point to
        6: [
            RenameKey("General", "game_path", "game_exe"),
            RenameKey("General", "xxmi_path", "xxmi_exe"),
        ],
        # every hotkey key ends in HK, the dev keys and account switch keys too
        7: [
            RenameKey("HotkeySettings", "Account0", "Account0HK"),
            RenameKey("HotkeySettings", "Account1", "Account1HK"),
            RenameKey("HotkeySettings", "Account2", "Account2HK"),
            RenameKey("HotkeySettings", "Account3", "Account3HK"),
            RenameKey("HotkeySettings", "Account4", "Account4HK"),
            RenameKey("HotkeySettings", "Account5", "Account5HK"),
            RenameKey("HotkeySettings", "Account6", "Account6HK"),
            RenameKey("HotkeySettings", "Account7", "Account7HK"),
            RenameKey("HotkeySettings", "Account8", "Account8HK"),
            RenameKey("HotkeySettings", "Account9", "Account9HK"),
            RenameKey("HotkeySettings", "HandleContextDX", "HandleContextDXHK"),
            RenameKey("Dev", "ShowPixel", "ShowPixelHK"),
            RenameKey("Dev", "TestFunction", "TestFunctionHK"),
            RenameKey("Dev", "KeyRecorder", "KeyRecorderHK"),
        ],
        # a conf from before the setup wizard belongs to an install that is already set up
        8: [SetKey("General", SETUP_DONE_KEY, 1)],
        # the suite hotkeys are named after the entrypoints they run
        9: [
            RenameKey("HotkeySettings", "DailiesHK", "DoErrandsHK"),
            RenameKey("HotkeySettings", "AutoCombatHK", "FarmMatsHK"),
            RenameKey("HotkeySettings", "BasicAutomatonHK", "DoDailiesHK"),
            RenameKey("HotkeySettings", "InteractiveAutomatonHK", "DoDailiesEnergyHK"),
            RenameKey("HotkeySettings", "PresetAutomatonHK", "DoDailiesEnergyPresetHK"),
        ],
        # launch modes are stored by key, not by their place in the menu; the table is the
        # numbering as it was, unknown values stay and open the launch menu
        10: [MapValue("General", "launchMode", {
            "0": "launch_menu", "1": "open_game", "2": "log_in", "3": "dailies",
            "4": "dailies_energy", "5": "outposts", "6": "hollow_zero", "7": "everything",
        })],
    },
)


ACCOUNTS = IniFile(
    version=3,
    header=r"""
        List of accounts that you want to use in the account switcher

        Edit using the editor""",
    sections=[
        Section("Account", [
            Key("AccountName", ""),
            Key("mail", ""),
            Key("passwd", "", secret=True),
            Key("uid", ""),
            Key("Server", "europe"),
            Key("coffee", 80),
            Key("DailiesArea", DailiesArea.Max()),
            Key("trainingTarget_column", 0),
            Key("trainingTarget_row", 0),
            Key("promoter_column", 1),
            Key("promoter_row", 1),
            Key("auto_temple", 0),
            Key("max_cards_per_run", 5),
            Key("end_screen", 1),
            # whether "Do everything" plays Hollow Zero and the Outposts
            Key("HollowZeroEnabled", 1),
            Key("OutpostsEnabled", 1),
            # changes from the default Hollow Zero agents, by game id: +1011 enables Anby, -1261 disables Jane
            Key("HollowZeroAgents", ""),
            Key("OutpostLockWeekly", 0),
            Key("OutpostMaxCommissions", 50),
            Key("OutpostEndAction", 0),
            Key("PresetModeSkipSelect", 0),
            Key("PresetModeStageTypeID", 0),
            Key("PresetModeStageID", 0),
            Key("PresetModeCoffee", 80),
            Key("MiyabiTeam", 0),
            Key("YsgTeam", 0),
            Key("YsgTeam2", 0),
            Key("RemielleTeam", 0),
            Key("MiyabiTeamEnabled", 0),
            Key("YsgTeamEnabled", 0),
            Key("YsgTeam2Enabled", 0),
            Key("RemielleTeamEnabled", 0),
            # team id the launcher and the macro menu fight with; 0 = none picked yet
            Key("DefaultTeam", 0),
            Key("StageTeams", ""),
            Key("Miyabi", 0),
            Key("YeShunguang", 0),
            Key("Remielle", 0),
        ], repeated=True),
        Section("Accounts", [Key("nextId", 0)]),
    ],
    migrations={
        # "I have this team" used to be a squad slot above 0
        2: [EnableTeamsWithASlot],
        # refills are planned per run in the stage picker now
        3: [DeleteKey("Account*", "use_battery_backup")],
    },
)


SAV = IniFile(
    version=4,
    header="## Saved state for {app}",
    sections=[
        Section("State", [
            Key("StageTypeID", 1),
            Key("StageID", 1),
            Key("NotoriousRuns", 3),
            # teams the new-team prompt already asked about; the ones older than the prompt start known
            Key("KnownTeams", "1,2,3"),
            # the last UID seen in game, and when
            Key("lastUid", ""),
            Key("lastUidAt", ""),
        ]),
        # when each account was last in game, for the account switcher
        Section("Account", [Key("lastUsedAt", "")], repeated=True),
    ],
    migrations={
        # both moved to Accounts.ini (PresetMode*) or dropped long ago
        1: [DeleteSection("RushMode"), DeleteSection("PresetMode")],
        # nothing ever read or wrote it
        2: [DeleteKey("State", "Battery")],
        # the default team is per account now (Accounts.ini DefaultTeam)
        3: [DeleteKey("State", "TeamPreset")],
        # the manager's stage pick travels with the run now, no longer through this file
        4: [DeleteSection("Remote")],
    },
)

FILES = {"conf": CONF, "accounts": ACCOUNTS, "sav": SAV}
