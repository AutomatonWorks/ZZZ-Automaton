from automaton_commons.screen.AllMarkers import AllMarkers
from automaton_commons.screen.ButtonKeys import ButtonKeys
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.PixelMarker import PixelMarker
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.QoLKey import QoLKey
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.AgentTabs import AgentTabs
from zzz_automaton.ui_navigation.keyhints.DiscSlots import DiscSlots
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps
from zzz_automaton.ui_navigation.Navigation import Back


class AgentScreen:

    PREVIOUS_AGENT = PixelDef("", Position.R, AspectRatio.U, "AgentScreen.PREVIOUS_AGENT", {
        Resolution.FHD: [1662, 51, Offset.NONE], Resolution.WUXGA: [1662, 111, Offset.NONE],
        Resolution.QHD: [2240, 67, Offset.NONE], Resolution.WQXGA: [2240, 147, Offset.NONE],
    })
    NEXT_AGENT = PixelDef("", Position.R, AspectRatio.U, "AgentScreen.NEXT_AGENT", {
        Resolution.FHD: [2422, 51, Offset.NONE], Resolution.WUXGA: [2422, 111, Offset.NONE],
        Resolution.QHD: [3258, 67, Offset.NONE], Resolution.WQXGA: [3258, 147, Offset.NONE],
    })
    BAR_CHEVRON = PixelDef("0x161616", Position.R, AspectRatio.U, "AgentScreen.BAR_CHEVRON", {
        Resolution.FHD: [1655, 51, Offset.NONE], Resolution.WUXGA: [1655, 111, Offset.NONE],
        Resolution.QHD: [2234, 68, Offset.NONE], Resolution.WQXGA: [2234, 148, Offset.NONE],
    })
    BAR = PixelDef("0x2C2C2C", Position.R, AspectRatio.U, "AgentScreen.BAR", {
        Resolution.FHD: [1644, 51, Offset.NONE], Resolution.WUXGA: [1644, 111, Offset.NONE],
        Resolution.QHD: [2218, 68, Offset.NONE], Resolution.WQXGA: [2218, 148, Offset.NONE],
    })
    # The chevron and the bar are only 22 shades apart.
    BAR_VARIATION = 10

    # AHK built SWITCH_KEYS once at load; it reads the QoL keys, so all() builds it after each settings save.
    # AHK told the screen apart by OCR of the Base Stats tab, which misreads while that tab is open (dark on
    # yellow) and made the hints blink; the tab bar's highlight pixels tell it apart instead.
    @classmethod
    def SwitchKeys(cls, marker) -> ButtonKeys:
        return ButtonKeys("Agent switch", marker, {
            QoLKey.Previous: cls.PREVIOUS_AGENT,
            QoLKey.Next: cls.NEXT_AGENT,
        }, KeyCaps.STYLE)

    @classmethod
    def BarMarker(cls) -> PixelMarker:
        return PixelMarker([cls.BAR_CHEVRON, cls.BAR], cls.BAR_VARIATION)

    @classmethod
    def DiscSlotKeys(cls) -> ButtonKeys:
        marker = AllMarkers(PixelMarker([Back.NORMAL, AgentTabs.EQUIPMENT_OPEN], AgentTabs.VARIATION), cls.BarMarker())
        return ButtonKeys("Equipment disc slots", marker, DiscSlots.Buttons(), KeyCaps.STYLE, DiscSlots.HintPositions())

    @classmethod
    def All(cls) -> list:
        marker = AllMarkers(AgentTabs.Marker(), cls.BarMarker())
        return [cls.SwitchKeys(marker), cls.DiscSlotKeys(), AgentTabs.Keys(marker)]
