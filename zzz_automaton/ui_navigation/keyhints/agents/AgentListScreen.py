from automaton_commons.i18n.Locale import Locale
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.ButtonKeys import ButtonKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps
from zzz_automaton.ui_navigation.Navigation import Back


# The agent list (the agent portraits grid): R opens Base, T Skills and the main action key Equipment.
# The screen is the back button plus the white labels of its three buttons.
class AgentListScreen:

    BASE_KEY = "r"
    SKILLS_KEY = "t"

    BASE_LABEL = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.BASE_LABEL", {
        Resolution.FHD: [1761, 809, Offset.NONE],
        Resolution.QHD: [2375, 1078, Offset.NONE],
    })
    SKILLS_LABEL = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.SKILLS_LABEL", {
        Resolution.FHD: [1782, 888, Offset.NONE],
        Resolution.QHD: [2404, 1184, Offset.NONE],
    })
    EQUIPMENT_LABEL = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.EQUIPMENT_LABEL", {
        Resolution.FHD: [1767, 970, Offset.NONE],
        Resolution.QHD: [2383, 1293, Offset.NONE],
    })

    # The same spots on the German labels.
    BASE_LABEL_DE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.BASE_LABEL_DE", {
        Resolution.FHD: [1722, 823, Offset.NONE],
        Resolution.QHD: [2323, 1097, Offset.NONE],
    })
    SKILLS_LABEL_DE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.SKILLS_LABEL_DE", {
        Resolution.FHD: [1874, 897, Offset.NONE],
        Resolution.QHD: [2525, 1196, Offset.NONE],
    })
    EQUIPMENT_LABEL_DE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "AgentListScreen.EQUIPMENT_LABEL_DE", {
        Resolution.FHD: [1891, 979, Offset.NONE],
        Resolution.QHD: [2548, 1305, Offset.NONE],
    })

    BASE_BUTTON = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.BASE_BUTTON", {
        Resolution.FHD: [1795, 817, Offset.NONE],
        Resolution.QHD: [2418, 1089, Offset.NONE],
    })
    SKILLS_BUTTON = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.SKILLS_BUTTON", {
        Resolution.FHD: [1814, 897, Offset.NONE],
        Resolution.QHD: [2444, 1196, Offset.NONE],
    })
    EQUIPMENT_BUTTON = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.EQUIPMENT_BUTTON", {
        Resolution.FHD: [1838, 979, Offset.NONE],
        Resolution.QHD: [2477, 1305, Offset.NONE],
    })

    BASE_HINT = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.BASE_HINT", {
        Resolution.FHD: [1660, 817, Offset.NONE],
        Resolution.QHD: [2240, 1089, Offset.NONE],
    })
    SKILLS_HINT = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.SKILLS_HINT", {
        Resolution.FHD: [1683, 897, Offset.NONE],
        Resolution.QHD: [2270, 1196, Offset.NONE],
    })
    EQUIPMENT_HINT = PixelDef("", Position.R, AspectRatio.U, "AgentListScreen.EQUIPMENT_HINT", {
        Resolution.FHD: [1705, 979, Offset.NONE],
        Resolution.QHD: [2300, 1305, Offset.NONE],
    })

    VARIATION = 25

    @classmethod
    def Labels(cls) -> list:
        if Locale.GameLang() == "de":
            return [cls.BASE_LABEL_DE, cls.SKILLS_LABEL_DE, cls.EQUIPMENT_LABEL_DE]
        return [cls.BASE_LABEL, cls.SKILLS_LABEL, cls.EQUIPMENT_LABEL]

    # Built after each settings save: Equipment follows the QoL main action key, the labels the game's language.
    @classmethod
    def All(cls) -> list:
        marker = PixelMarker([Back.NORMAL, *cls.Labels()], cls.VARIATION)
        buttons = {cls.BASE_KEY: cls.BASE_BUTTON, cls.SKILLS_KEY: cls.SKILLS_BUTTON,
                   QoLKey.MainAction: cls.EQUIPMENT_BUTTON}
        hints = {cls.BASE_KEY: cls.BASE_HINT, cls.SKILLS_KEY: cls.SKILLS_HINT, QoLKey.MainAction: cls.EQUIPMENT_HINT}
        return [ButtonKeys("Agent list", marker, buttons, KeyCaps.STYLE, hints)]
