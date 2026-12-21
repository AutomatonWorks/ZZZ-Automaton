from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import TickCount
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.utils.hotkeys.Key import Key

# =======================================================================================
# The TV's accelerated playback, which the maze run turns back to normal speed
# =======================================================================================

class MazePlayback:
    SKIP_ICON_ACCELERATED = PixelDef("0xC8B810", Position.L, AspectRatio.U, "MazePlayback.SKIP_ICON_ACCELERATED", {
        Resolution.FHD: [194, 44, 224, 60, Offset.NONE], Resolution.WUXGA: [194, 104, 224, 120, Offset.NONE],
        Resolution.QHD: [258, 58, 299, 80, Offset.NONE], Resolution.WQXGA: [258, 138, 299, 160, Offset.NONE]
    })

    ACCELERATED_VARIATION = 70
    ACCELERATION_COOLDOWN = 800

    lastPlaybackToggle = 0

    # T toggles, so it is only pressed while the accelerated icon shows and not again until the icon had time to change.
    # Returns True while playback is accelerated. Never ask this on the battlefield, the character portrait
    # sits where the icon is and its skin color passes for the accelerated yellow.
    @classmethod
    def DisableAcceleration(cls):
        if not cls.SKIP_ICON_ACCELERATED.Wait(25, cls.ACCELERATED_VARIATION, False):
            return False
        if (TickCount() - cls.lastPlaybackToggle) >= cls.ACCELERATION_COOLDOWN:
            Logger.Log("Playback is accelerated, pressing " + Key.PlaybackSpeed, LogLevel.DEBUG)
            SendKey(Key.PlaybackSpeed)
            cls.lastPlaybackToggle = TickCount()
        return True
