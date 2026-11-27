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
        Resolution.FHD: [1662, 51, Offset.NONE],
        Resolution.QHD: [2240, 67, Offset.NONE],
    })
    NEXT_AGENT = PixelDef("", Position.R, AspectRatio.U, "AgentScreen.NEXT_AGENT", {
        Resolution.FHD: [2422, 51, Offset.NONE],
        Resolution.QHD: [3258, 67, Offset.NONE],
    })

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
    def DiscSlotKeys(cls) -> ButtonKeys:
        marker = PixelMarker([Back.NORMAL, AgentTabs.EQUIPMENT_OPEN], AgentTabs.VARIATION)
        return ButtonKeys("Equipment disc slots", marker, DiscSlots.Buttons(), KeyCaps.STYLE, DiscSlots.HintPositions())

    @classmethod
    def All(cls) -> list:
        marker = AgentTabs.Marker()
        return [cls.SwitchKeys(marker), cls.DiscSlotKeys(), AgentTabs.Keys(marker)]
