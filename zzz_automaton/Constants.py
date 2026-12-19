# ==============================================
# App constants
# ==============================================

class App:
    name = "ZZZ-Automaton"
    gameExecutable = "ZenlessZoneZero.exe"
    minCommons = "2.79.14"
    # GitHub repo whose releases carry the exe (updates.AppUpdater)
    releaseRepo = "AutomatonWorks/ZZZ-Automaton"
    ZOOM_AMOUNT = 50
    exclamationColor = "0xFF0100"
    calendarUrl = "https://raw.githubusercontent.com/AutomatonWorks/API/main/zzz-calendar.json"


# Set by the stage-select tests so stage clicks are only simulated
testingMode = False


class Ini:
    class Accounts:
        NAME = "Accounts"

        class Section:
            ACCOUNT = "Account"

    class Config:
        NAME = App.name

        class Section:
            GENERAL = "General"
            GAME = "GameSettings"
            PRESET_POSITION = "TeamPresetPosition"
            MINDSCAPES = "Mindscapes"
            EVENT_REMINDERS = "EventReminders"
            GAME_KEYS = "GameKeySettings"
            HOTKEYS = "HotkeySettings"
            DEV = "Dev"

    class Save:
        NAME = App.name

        class Section:
            STATE = "State"


class Vector:
    X = 1
    Y = 2  # AHK wrote `y`; AHK names are case-insensitive and callers use Vector.Y


# ==============================================
# GUI button position indexes
# ==============================================

class TrainingOptions:
    TRAINING_TARGET = 1
    COMBAT_SIMULATION = 2
    AREA_PATROL = 3
    EXPERT_CHALLENGE = 4
    NOTORIOUS_HUNT = 5


class CombatOptions:
    PERIODIC_CONQUEST = 1
    SHIYU_DEFENSE = 2
    DEADLY_ASSAULT = 3
    THRESHOLD_SIMULATION = 4
    BATTLE_TRIAL = 5


class BattleTrialType:
    PERMANENT = "Simulated Battle Trial"
    EVENT = "Battle Trial: Tidal Wave"


class CombatSimIndex:
    BASIC_MATERIAL = 1
    AGENT_PROMOTION = 2
    WENGINE_MODIFICATION = 3
    AGENT_SKILL = 4


# ==============================================
# Coffee battery values (game domain)
# GUI styling/text constants live in gui\GUIConstants.ahk2
# ==============================================

class Coffee:
    ESPRESSO = 60
    SPECIAL = 80


# Battery of one Notorious Hunt run with Pursuit of the Depths on (no free weekly attempts left)
PURSUIT_OF_THE_DEPTHS_COST = 60


# Battery amount assumed when a saved or remote value is missing or invalid
class BatteryDefaults:
    AMOUNT = 80


# ==============================================
# ASCII Art
#     created with https://coddy.tech/tools/ascii-art-generator
#     or https://patorjk.com/software/taag/#p=display
# ==============================================

asciiArtAutoCombat = [
    " ███  █   █ █████  ███   ███   ███  █   █ ████   ███  █████",
    "█   █ █   █   █   █   █ █     █   █ ██ ██ █   █ █   █   █  ", 
    "█████ █   █   █   █   █ █     █   █ █ █ █ ████  █████   █  ",
    "█   █ █   █   █   █   █ █     █   █ █   █ █   █ █   █   █  ",
    "█   █  ███    █    ███   ███   ███  █   █ ████  █   █   █  "
]

asciiArtPreset = [
    "████  ████  █████  ████ █████ █████",
    "█   █ █   █ █     █     █       █  ",
    "████  ████  ████   ███  ████    █  ", 
    "█     █  █  █         █ █       █  ",
    "█     █   █ █████ ████  █████   █  "
]


# ==============================================
# Other stuff that is too early to sort
# ==============================================

class CharacterIconPosition:
    BP_AND_SE = 1
    BP_OR_SE = 2
    NOTHING = 3


class InventoryTab:
    WENGINES = 1
    DISCS = 2
    ALL = 9


class CombatStatus:
    BATTLE_COMPLETED = 1
    BATTLE_CONTINUE = 2
    KIA_RETRY = 3
    KIA_GIVE_UP = 4
    BATTLE_TRIAL_RESTART = 5
    BATTLE_TRIAL_PAUSE = 6
    # the manager held the run past its time limit: the runs left are skipped
    BATTLE_STOPPED = 7


# ==============================================
# Hollow Zero maze tiles, one char per tile in a maze pattern
# ==============================================

class MazeTile:
    EMPTY = "."
    WALL = "W"
    OPEN = "O"
    FINISH = "F"
    PLAYER = "P"
    BLOCK = "B"
    ENEMY = "E"
    EVENT = "V"
    NPC = "N"
    REWARD = "R"
    GATE = "G"
    CHALLENGE = "C"
    SHOP = "S"
    HEALTH = "H"
