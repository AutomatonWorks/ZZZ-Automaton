from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.markers.AllMarkers import AllMarkers
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation.ButtonKeys import ButtonKeys
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.keyhints.agents.AgentTabs import AgentTabs
from zzz_automaton.ui_navigation.keyhints.equipment.DiscSlots import DiscSlots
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
    # Both stay clear of the Q cap: a hint is capturable while the status overlay is off, and a marker under it
    # made the hints blink. The "<" chevron is no use either: it turns yellow on hover.
    BAR_RIM = PixelDef("0x333333", Position.R, AspectRatio.U, "AgentScreen.BAR_RIM", {
        Resolution.FHD: [1663, 26, Offset.NONE], Resolution.WUXGA: [1663, 86, Offset.NONE],
        Resolution.QHD: [2244, 35, Offset.NONE], Resolution.WQXGA: [2244, 115, Offset.NONE],
    })
    BAR = PixelDef("0x2E2E2E", Position.R, AspectRatio.U, "AgentScreen.BAR", {
        Resolution.FHD: [1684, 36, Offset.NONE], Resolution.WUXGA: [1684, 96, Offset.NONE],
        Resolution.QHD: [2272, 48, Offset.NONE], Resolution.WQXGA: [2272, 128, Offset.NONE],
    })
    # The bag's dark panels come within 12 shades of the bar.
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
        return PixelMarker([cls.BAR_RIM, cls.BAR], cls.BAR_VARIATION)

    @classmethod
    def DiscSlotKeys(cls) -> ButtonKeys:
        marker = AllMarkers(PixelMarker([Back.NORMAL, AgentTabs.EQUIPMENT_OPEN], AgentTabs.VARIATION), cls.BarMarker())
        return ButtonKeys("Equipment disc slots", marker, DiscSlots.Buttons(), KeyCaps.STYLE, DiscSlots.HintPositions())

    @classmethod
    def All(cls) -> list:
        marker = AllMarkers(AgentTabs.Marker(), cls.BarMarker())
        return [cls.SwitchKeys(marker), cls.DiscSlotKeys(), AgentTabs.Keys(marker)]
