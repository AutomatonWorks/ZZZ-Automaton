from automaton_commons.gui.StageSelectCore import PresetStageIDs
from automaton_commons.types.LaunchOptionCore import LaunchOptionCore
from zzz_automaton.types.StageDatabase import StageDatabase


# ==============================================
# LaunchOption: the launch modes plus their display labels and hover help.
#
# Single source of truth, shared by the Launch GUI (button grid) and the
# config editor (launchMode dropdown), so both always show the same names.
# ==============================================
class LaunchOption(LaunchOptionCore):
    LAUNCH_GUI = 0
    LAUNCH = 1
    LAUNCH_LOGIN = 2
    DAILIES = 3
    DAILIES_ENERGY = 4
    OUTPOST = 5
    HOLLOW_ZERO = 6
    EVERYTHING = 7

    # id -> {key, label, tip, ...}, fields described in LaunchOptionCore. Order here is the launch menu order.
    BUTTONS = {
        LAUNCH: {"key": "open_game", "endsInGame": True, "label": "Open the game",
            "tip": "Just starts ZZZ and stops at the login screen so you can log in yourself."},
        LAUNCH_LOGIN: {"key": "log_in", "endsInGame": True, "label": "Log in",
            "tip": "Starts ZZZ, logs in and leaves you in the open world."},
        DAILIES: {"key": "dailies", "label": "Do dailies",
            "tip": "Starts ZZZ, logs in and claims your Battle Pass, mail, and daily missions."},
        DAILIES_ENERGY: {"key": "dailies_battery", "needsStage": True, "label": "Do dailies and battery",
            "tip": lambda *_: ("Starts ZZZ, logs in, does your dailies, then uses all battery.\n"
                "Currently configured auto-farm stage: " + LaunchOption.SelectedPresetStage())},
        OUTPOST: {"key": "outposts", "label": "Do outpost",
            "tip": "Starts ZZZ, logs in and runs your Outpost commissions."},
        HOLLOW_ZERO: {"key": "hollow_zero", "label": "Do HZ Withered Domain",
            "tip": "Starts ZZZ, logs in and runs Hollow Zero until this week's rewards are all claimed."},
        EVERYTHING: {"key": "everything", "needsStage": True, "label": "Do everything",
            "tip": lambda *_: ("Starts ZZZ, logs in, does your dailies, uses all battery, runs Hollow Zero "
                "and completes your Outpost commissions.\n"
                "Currently configured auto-farm stage: " + LaunchOption.SelectedPresetStage())},
    }

    @staticmethod
    def SelectedPresetStage() -> str:
        ids = PresetStageIDs()
        if (ids[0] == 0) or (ids[1] == 0):
            return "not configured yet"
        return StageDatabase.GetInstance().GetNameByID(ids[0], ids[1])
