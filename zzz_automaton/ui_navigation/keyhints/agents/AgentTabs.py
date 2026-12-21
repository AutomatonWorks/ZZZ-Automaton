from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.TabKeys import TabKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from yorha.vision.PixelGroup import AnyOf
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps
from zzz_automaton.ui_navigation.Navigation import Back


# Left/Right walk the agent screen's Base Stats / Skills / Equipment tabs.
# The open tab is the one whose highlight shows. The highlight pulses from 0x92BC00 to 0xFFDE00 about once a second,
# so the check takes the middle of that range with a wide variation. The back button plus one highlight is the agent
# screen. The check row sits below the tab label: higher up, the yellow "Delegated Commission in Progress" toast on the
# stage screens reaches the Equipment pixel.
class AgentTabs:

    BASE_STATS = PixelDef("", Position.R, AspectRatio.U, "AgentTabs.BASE_STATS", {
        Resolution.FHD: [1793, 998, Offset.NONE],
        Resolution.QHD: [2417, 1330, Offset.NONE],
    })
    SKILLS = PixelDef("", Position.R, AspectRatio.U, "AgentTabs.SKILLS", {
        Resolution.FHD: [2044, 998, Offset.NONE],
        Resolution.QHD: [2752, 1330, Offset.NONE],
    })
    EQUIPMENT = PixelDef("", Position.R, AspectRatio.U, "AgentTabs.EQUIPMENT", {
        Resolution.FHD: [2295, 998, Offset.NONE],
        Resolution.QHD: [3087, 1330, Offset.NONE],
    })

    BASE_STATS_OPEN = PixelDef("0xC8CD00", Position.R, AspectRatio.U, "AgentTabs.BASE_STATS_OPEN", {
        Resolution.FHD: [1748, 1018, Offset.NONE],
        Resolution.QHD: [2357, 1358, Offset.NONE],
    })
    SKILLS_OPEN = PixelDef("0xC8CD00", Position.R, AspectRatio.U, "AgentTabs.SKILLS_OPEN", {
        Resolution.FHD: [2001, 1018, Offset.NONE],
        Resolution.QHD: [2692, 1358, Offset.NONE],
    })
    EQUIPMENT_OPEN = PixelDef("0xC8CD00", Position.R, AspectRatio.U, "AgentTabs.EQUIPMENT_OPEN", {
        Resolution.FHD: [2250, 1018, Offset.NONE],
        Resolution.QHD: [3027, 1358, Offset.NONE],
    })

    LEFT_HINT = PixelDef("", Position.R, AspectRatio.U, "AgentTabs.LEFT_HINT", {
        Resolution.FHD: [1623, 998, Offset.NONE],
        Resolution.QHD: [2190, 1330, Offset.NONE],
    })
    RIGHT_HINT = PixelDef("", Position.R, AspectRatio.U, "AgentTabs.RIGHT_HINT", {
        Resolution.FHD: [2466, 998, Offset.NONE],
        Resolution.QHD: [3315, 1330, Offset.NONE],
    })

    VARIATION = 70

    @classmethod
    def Tabs(cls) -> list:
        return [(cls.BASE_STATS_OPEN, cls.BASE_STATS), (cls.SKILLS_OPEN, cls.SKILLS), (cls.EQUIPMENT_OPEN, cls.EQUIPMENT)]

    @classmethod
    def Marker(cls) -> PixelMarker:
        return PixelMarker([Back.NORMAL, AnyOf(*[openPixel for openPixel, _ in cls.Tabs()])], cls.VARIATION)

    # Built after each settings save: the keys are QoL keys.
    @classmethod
    def Keys(cls, marker) -> TabKeys:
        return TabKeys("Agent tabs", marker, cls.Tabs(), QoLKey.Left, QoLKey.Right,
                       {QoLKey.Left: cls.LEFT_HINT, QoLKey.Right: cls.RIGHT_HINT}, KeyCaps.STYLE, cls.VARIATION,
                       ("left", "right"))
