from __future__ import annotations

from automaton_gui.config.Inischema import FindSchema, LoadSchema
from automaton_gui.runtime.I18n import T
from automaton_gui.screens.settings.GeneralTabs import GeneralTabs, LaunchDisplaySettings
from automaton_gui.screens.settings.QolSettings import QolButtonsTab
from automaton_gui.screens.settings.schema.SettingsSchema import (
    BoolSetting,
    ChoiceSetting,
    GameKeySetting,
    GridSection,
    Group,
    HotkeySetting,
    LabeledSection,
    NumberSetting,
    PasswordSetting,
    RosterItem,
    RosterSetting,
    Setting,
    SettingGroup,
    SettingTab,
    TextSetting,
)
from automaton_gui.screens.settings.schema.SharedSettings import (
    AccountSwitcherSection,
    AutomatonControlsTab,
    GameKeysTab,
    MacrosTab,
    ModsToggleSection,
    TeamHoverSetting,
    XxmiSettings,
)
from zzz_automaton.types.AgentDatabase import AgentDatabase

# Per-game conf schema: the field lists conf_common.py's general_editor/
# KeybindsEditor wrap into IniEditors, plus AccountSchema (used directly by
# account_manager.py) and the small set of key strings/constants shared
# between account_manager.py and launch.py.

APP_NAME = "ZZZ-Automaton"
# the file names the game executable may have; the setup and General settings refuse any other
GAME_EXE_NAMES = ("ZenlessZoneZero.exe",)
# the game's id in HoYoPlay, to find its executable; "" for a game that is not there
HOYOPLAY_ID = "nap_global"

# defaults come from the INI schema, app/utils/config/IniGenerator.py
INI_FILES = LoadSchema(FindSchema(__file__)).FILES
CONF = INI_FILES["conf"]
ACCOUNTS = INI_FILES["accounts"]


def GeneralSchema(
    languages: list,
    languageDefault: object,
    launchModes: list,
    accountChoices: list | None = None,
    strings: dict | None = None,
) -> list[SettingTab]:
    def Gt(key: str, default: str) -> str:
        return T(strings, f"general_settings.{key}", default)

    return GeneralTabs(
        CONF,
        strings,
        gameExeHelp=(
            "Path to your ZZZ installation exe."
        ),
        languages=languages,
        languageDefault=languageDefault,
        launchModes=launchModes,
        accountChoices=accountChoices,
        activeAccountHelp=(
            "Which account the automaton runs as. Each account has its own "
            "coffee, promoter, team presets and mindscapes (set them under Account "
            "settings).\nThe account switcher hotkeys and the launch window's "
            "account selector also change this."
        ),
        languageHelp="Language of the app and of the game. Set the text language in the game to the same one.",
        launchExtras=[*XxmiSettings(strings), _Dx12Setting(strings)],
        advancedExtras=[TeamHoverSetting(CONF, strings)],
        automatonSections=[
            LabeledSection(
                "EventReminders",
                Gt("section_event_reminders", "Event reminders"),
                BoolSetting(
                    "pre_combat_reminder",
                    Gt("pre_combat_reminder.label", "Pre-combat reminder"),
                    default=CONF.Default("EventReminders", "pre_combat_reminder"),
                    help=Gt(
                        "pre_combat_reminder.help",
                        "A reminder for various important Events, shown before you select a "
                        "stage in the GUI.\nEvent dates come from the published calendar, checked on startup.",
                    ),
                ),
            ),
        ],
    )


def _Dx12Setting(strings: dict | None) -> Setting:
    return BoolSetting(
        "dx12_support",
        T(strings, "general_settings.dx12_support.label", "DirectX 12 support"),
        default=CONF.Default("General", "dx12_support"),
        help=T(strings, "general_settings.dx12_support.help", "Launch the game in DirectX 12 mode."),
    )


def LaunchOptions(strings: dict | None = None) -> list[Setting]:
    """The [General] launch settings the setup wizard's Game step shows under the executables."""
    return [_Dx12Setting(strings), *LaunchDisplaySettings(CONF, strings)]


def KeybindsSchema(strings: dict | None = None) -> list[SettingTab]:
    def Kt(key: str, default: str) -> str:
        return T(strings, f"keybinds.{key}", default)

    def Hk(key: str, labelKey: str, labelDefault: str) -> Setting:
        return HotkeySetting(key, Kt(labelKey, labelDefault), default=CONF.Default("HotkeySettings", key))

    def Gk(key: str, labelKey: str, labelDefault: str, group: str = GENERAL_KEYS) -> Setting:
        return GameKeySetting(key, Kt(labelKey, labelDefault), default=CONF.Default("GameKeySettings", key),
                              conflictGroup=group)

    def Bk(key: str, labelKey: str, labelDefault: str) -> Setting:
        return Gk(key, labelKey, labelDefault, BATTLE_KEYS)

    return [
        MacrosTab(
            strings,
            LabeledSection(
                "HotkeySettings",
                Kt("section_macros", "Hotkeys - Macros"),
                Hk("DoErrandsHK", "do_errands", "Do errands"),
                Hk("BattlePassHK", "battle_pass", "Battle pass"),
                Hk("MailHK", "mail", "Mail"),
                Hk("CleanInventoryHK", "clean_inventory", "Clean inventory"),
                Hk("ExitGameHK", "exit_game", "Exit game"),
                Hk("RelogHK", "relog", "Relog"),
                Hk("OutpostHK", "outposts", "Outposts"),
                Hk("HandleContextHK", "contextual_macro", "Contextual macro"),
            ),
            LabeledSection(
                "HotkeySettings",
                Kt("section_combos", "Hotkeys - Combos and suites"),
                Hk("FarmMatsHK", "farm_mats", "Farm mats"),
                Hk("DoDailiesHK", "do_dailies", "Do dailies"),
                Hk("DoDailiesEnergyHK", "do_dailies_energy", "Do dailies and battery"),
                Hk("DoDailiesEnergyPresetHK", "do_dailies_energy_preset", "Do preset stage"),
            ),
            AccountSwitcherSection(CONF, strings),
        ),
        AutomatonControlsTab(CONF, strings),
        GameKeysTab(
            strings,
            GridSection(
                "GameKeySettings",
                Kt("section_general_keys", "General keys"),
                [Gk("characters_key", "characters", "Characters"), Gk("events_key", "events", "Events")],
                [Gk("compendium_key", "compendium", "Compendium"), Gk("battlepass_key", "battle_pass", "Battle pass")],
                [Gk("bag_key", "bag", "Bag"), Gk("inter_knot_key", "inter_knot", "Inter-Knot")],
                [Gk("playback_speed_key", "playback_speed", "Playback speed"),
                 Gk("interact_key", "interact", "Interact")],
                [Gk("function_menu", "function_menu", "Function menu"),
                 Gk("shortcut_wheel_key", "shortcut_wheel", "Shortcut wheel")],
            ),
            GridSection(
                "GameKeySettings",
                Kt("section_battle_keys", "Battle keys"),
                [Bk("switch_previous_key", "switch_previous", "Switch Character - Previous"),
                 Bk("special_attack_key", "special_attack", "Special attack")],
                [Bk("switch_next_key", "switch_next", "Switch Character - Next"), Bk("ultimate_key", "ultimate", "Ultimate")],
            ),
            ModsToggleSection(CONF, strings, conflictGroup=GENERAL_KEYS),
            columns=1,
        ),
        QolButtonsTab(CONF, strings),
    ]


# ---- editor factories (callback-based; the channel adapter is S16) -----------


DAILIES_AREA_DEFAULT = ACCOUNTS.Default("Account", "DailiesArea")  # Latest region

# The account-level keys the preset launch modes (4/7) and the launch window's
# account selector read - renamed with a PresetMode prefix so they cannot
# collide with anything else in a section that already holds a dozen other
# keys. AccountName is unrelated (a free-text display label) but lives here for
# the same reason: both this schema and account_manager.py need the literal
# key string, so it is defined once.
PRESET_TYPE_KEY = "PresetModeStageTypeID"
PRESET_STAGE_KEY = "PresetModeStageID"
PRESET_SKIP_KEY = "PresetModeSkipSelect"
ACCOUNT_NAME_KEY = "AccountName"
HOLLOW_ZERO_ENABLED_KEY = "HollowZeroEnabled"
HOLLOW_ZERO_AGENTS_KEY = "HollowZeroAgents"
OUTPOSTS_ENABLED_KEY = "OutpostsEnabled"
OUTPOST_LOCK_KEY = "OutpostLockWeekly"
OUTPOST_MAX_KEY = "OutpostMaxCommissions"
OUTPOST_ACTION_KEY = "OutpostEndAction"
# the coffee DoDailiesEnergyPreset drinks; no row in the account form (OnPresetSaved copies "coffee" into it), only the
# manager's stage modal edits it
PRESET_COFFEE_SETTING = "PresetModeCoffee"
OPTIMIZE_RUNS = True

# conflict groups of the Game tab: a general key may match a battle key, they are pressed in different places
GENERAL_KEYS = "general"
BATTLE_KEYS = "battle"

MAIL_FIELD_WIDTH = 210
COFFEE_FIELD_WIDTH = 64
# Matches DailiesArea.WAIFEI.
WAIFEI_AREA = 2


def AccountSchema(
    dailiesAreas: list,
    dailiesDefault: object,
    strings: dict | None = None,
) -> list[SettingGroup]:
    """The per-account form, grouped into titled bands.

    Labels inside a titled group drop the prefix the title already carries
    ("Column", not "Training target column"), which is the point of the grouping.

    The preset stage itself is NOT a Setting here - AccountManagerGUI opens
    the same StageSelectGUI picker the launch window uses (a button, not two
    dropdowns) and writes PRESET_TYPE_KEY/PRESET_STAGE_KEY directly, the same
    way the launch window's own "Preset stage" button does. Reusing the
    picker outright meant there was no dependent stage-list-per-type problem
    left to solve here at all.
    """
    def At(key: str, default: str) -> str:
        return T(strings, f"account_settings.{key}", default)

    return [
        _AccountGroup(At),
        _DailiesGroup(At, dailiesAreas, dailiesDefault),
        _TrainingTargetGroup(At),
        _RunGroup(At),
        _HollowZeroAndOutpostsGroup(At),
        Group(At("group.auto_farm", "Preset stage"), [BoolSetting(
            PRESET_SKIP_KEY,
            At("preset_skip.label", "Skip stage picker"),
            default=ACCOUNTS.Default("Account", "PresetModeSkipSelect"),
            help=At("preset_skip.help", "Run saved stage, no picker."),
        )]),
    ]


def PresetRemoteSettings(strings: dict | None = None) -> list:
    """The settings the manager edits beside the preset stage without a row in the account form."""
    return [ChoiceSetting(
        PRESET_COFFEE_SETTING,
        T(strings, "account_settings.preset_coffee.label", "Preset coffee"),
        [80, 60],
        default=ACCOUNTS.Default("Account", PRESET_COFFEE_SETTING),
        width=COFFEE_FIELD_WIDTH,
    )]


def _AccountGroup(At) -> SettingGroup:
    accountName = TextSetting(
        ACCOUNT_NAME_KEY,
        At("account_name.label", "Name"),
        default=ACCOUNTS.Default("Account", "AccountName"),
        help=At("account_name.help", "Label in the account list."),
    )
    mail = TextSetting(
        "mail", At("mail.label", "Mail"), width=MAIL_FIELD_WIDTH, help=At("mail.help", "Game login mail."),
    )
    password = PasswordSetting(
        "passwd", At("password.label", "Password"), help=At("password.help", "Encrypted for this Windows user."),
    )
    server = ChoiceSetting(
        "Server",
        At("server.label", "Server"),
        [
            ("america", At("server.america", "America (UTC-5)")),
            ("europe", At("server.europe", "Europe (UTC+1)")),
            ("asia", At("server.asia", "Asia / TW, HK, MO (UTC+8)")),
        ],
        default=ACCOUNTS.Default("Account", "Server"),
        help=At("server.help", "Sets the reset time zone."),
    )
    uid = TextSetting(
        "uid", At("uid.label", "UID"), digitsOnly=True, help=At("uid.help", "Checked in game before a run on this account."),
    )
    return Group(At("group.account", "Account"), [accountName, mail], [server, password], [uid])


def _DailiesGroup(At, dailiesAreas: list, dailiesDefault: object) -> SettingGroup:
    dailiesArea = ChoiceSetting(
        "DailiesArea",
        At("dailies_area.label", "Dailies area"),
        dailiesAreas,
        default=dailiesDefault,
        help=At("dailies_area.help", "Where dailies run."),
    )
    autoTemple = BoolSetting(
        "auto_temple",
        At("auto_temple.label", "Auto Temple administration"),
        default=ACCOUNTS.Default("Account", "auto_temple"),
        help=At("auto_temple.help", "Run Temple automatically."),
        shownWhen=("DailiesArea", WAIFEI_AREA),
    )
    coffee = ChoiceSetting(
        "coffee",
        At("coffee.label", "Daily coffee"),
        [80, 60],
        default=ACCOUNTS.Default("Account", "coffee"),
        help=At("coffee.help", "Coffee to drink daily."),
        width=COFFEE_FIELD_WIDTH,
    )
    promoterColumn = NumberSetting(
        "promoter_column", At("promoter_column.label", "Promoter column \u2194"),
        default=ACCOUNTS.Default("Account", "promoter_column"), min=1, max=8,
        help=At("promoter_column.help", "Promoter grid column."),
    )
    promoterRow = NumberSetting(
        "promoter_row", At("promoter_row.label", "Promoter row \u2195"),
        default=ACCOUNTS.Default("Account", "promoter_row"), min=1, max=3,
        help=At("promoter_row.help", "Promoter grid row."),
    )
    return Group(
        At("group.dailies", "Dailies"),
        [dailiesArea, autoTemple],
        [coffee],
        [promoterColumn, promoterRow],
    )


def _TrainingTargetGroup(At) -> SettingGroup:
    targetHelp = At("training_target.help", "Character to target. 0 = none.")
    targetColumn = NumberSetting(
        "trainingTarget_column", At("column.label", "Column \u2194"),
        default=ACCOUNTS.Default("Account", "trainingTarget_column"), min=0, max=6, help=targetHelp,
    )
    targetRow = NumberSetting(
        "trainingTarget_row", At("row.label", "Row \u2195"),
        default=ACCOUNTS.Default("Account", "trainingTarget_row"), min=0, help=targetHelp,
    )
    return Group(At("group.training_target", "Training target"), [targetColumn, targetRow])


def _RunGroup(At) -> SettingGroup:
    maxCards = NumberSetting(
        "max_cards_per_run",
        At("max_cards_per_run.label", "Max cards per run"),
        default=ACCOUNTS.Default("Account", "max_cards_per_run"), min=1, max=5,
        help=At("max_cards_per_run.help", "Cards used per run."),
    )
    endScreen = ChoiceSetting(
        "end_screen",
        At("end_screen.label", "End screen"),
        [
            [1, At("end_screen.option_events", "Events")],
            [0, At("end_screen.option_bag", "Bag")],
            [2, At("end_screen.option_characters", "Characters")],
        ],
        default=ACCOUNTS.Default("Account", "end_screen"),
        help=At("end_screen.help", "Screen to finish on."),
    )
    return Group(At("group.run", "Run options"), [maxCards, endScreen])


def _HollowZeroAndOutpostsGroup(At) -> SettingGroup:
    newestFirst = [RosterItem(agent.id, agent.gameName, agent.image, agent.rank, agent.hollowZero)
                   for agent in reversed(AgentDatabase.AGENTS)]
    hollowZeroEnabled = BoolSetting(
        HOLLOW_ZERO_ENABLED_KEY,
        At("hollow_zero_enabled.label", "Enable Hollow Zero"),
        default=ACCOUNTS.Default("Account", HOLLOW_ZERO_ENABLED_KEY),
        help=At("hollow_zero_enabled.help", "Hollow Zero as part of Do everything."),
    )
    hollowZeroAgents = RosterSetting(
        HOLLOW_ZERO_AGENTS_KEY,
        At("hollow_zero_agents.label", "Hollow Zero agents"),
        newestFirst,
        default=ACCOUNTS.Default("Account", HOLLOW_ZERO_AGENTS_KEY),
        help=At("hollow_zero_agents.help", "Agents that can do Hollow Zero alone."),
        enabledBy=HOLLOW_ZERO_ENABLED_KEY,
    )
    outpostsEnabled = BoolSetting(
        OUTPOSTS_ENABLED_KEY,
        At("outposts_enabled.label", "Enable Commissions"),
        default=ACCOUNTS.Default("Account", OUTPOSTS_ENABLED_KEY),
        help=At("outposts_enabled.help", "Outposts as part of Do everything."),
    )
    outpostLock = BoolSetting(
        OUTPOST_LOCK_KEY,
        At("outpost_lock.label", "Lock Outposts at weekly cap"),
        default=ACCOUNTS.Default("Account", OUTPOST_LOCK_KEY),
        help=At("outpost_lock.help", "Stop at 1000 weekly points."),
    )
    outpostMax = NumberSetting(
        OUTPOST_MAX_KEY,
        At("outpost_max.label", "Outposts per run"),
        default=ACCOUNTS.Default("Account", OUTPOST_MAX_KEY), min=0, max=999,
        help=At("outpost_max.help", "Commissions per run. 0 = no limit."),
        disabledBy=OUTPOST_LOCK_KEY,
        enabledBy=OUTPOSTS_ENABLED_KEY,
    )
    outpostAction = ChoiceSetting(
        OUTPOST_ACTION_KEY,
        At("outpost_action.label", "After Outposts"),
        [
            [0, At("outpost_action.option_nothing", "Nothing")],
            [1, At("outpost_action.option_sleep", "Sleep computer")],
            [2, At("outpost_action.option_shutdown", "Shutdown computer")],
            [3, At("outpost_action.option_minimize", "Minimize game")],
            [4, At("outpost_action.option_close", "Close game")],
        ],
        default=ACCOUNTS.Default("Account", OUTPOST_ACTION_KEY),
        help=At("outpost_action.help", "Do this when finished."),
        disabledBy=OUTPOST_LOCK_KEY,
    )
    return Group(
        At("group.outposts", "Hollow Zero and Outposts"),
        [hollowZeroEnabled, hollowZeroAgents],
        [outpostsEnabled, outpostMax],
        [outpostLock, outpostAction],
    )
