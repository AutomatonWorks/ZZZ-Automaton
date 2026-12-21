from automaton_commons.utils.hotkeys.KeyCore import KeyCore

# Example
# GET -> Key.Bag -> returns "b"
# USE -> SendKey(Key.Bag)


class _KeyProperty:
    # AHK static `=>` property: read on every access through KeyCore.get (which caches the ini value)
    def __init__(self, iniKey, default):
        self._iniKey = iniKey
        self._default = default

    def __get__(self, instance, owner):
        return owner.Get(self._iniKey, self._default)


class Key(KeyCore):
    Characters = _KeyProperty("characters_key", "c")
    Events = _KeyProperty("events_key", "F1")
    Compendium = _KeyProperty("compendium_key", "F2")
    BattlePass = _KeyProperty("battlepass_key", "F3")
    Bag = _KeyProperty("bag_key", "b")
    InterKnot = _KeyProperty("inter_knot_key", "j")
    PlaybackSpeed = _KeyProperty("playback_speed_key", "t")
    Interact = _KeyProperty("interact_key", "f")
    SwitchPrevious = _KeyProperty("switch_previous_key", "c")
    SwitchNext = _KeyProperty("switch_next_key", "space")
    SpecialAttack = _KeyProperty("special_attack_key", "e")
    Ultimate = _KeyProperty("ultimate_key", "q")
    ShortcutWheel = _KeyProperty("shortcut_wheel_key", "Tab")
    Function = _KeyProperty("function_menu", "\\")
