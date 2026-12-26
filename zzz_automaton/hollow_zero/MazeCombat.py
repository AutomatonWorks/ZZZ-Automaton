from automaton_commons.LibCommon import MoveCamByDegree, SendKey
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameCenter,
    GetGameClientSize,
    Position,
    Resolution,
)
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Random, SetTimer, Sleep, TickCount
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team_Solo import Team_Solo
from zzz_automaton.hollow_zero.maze.MazeDotReader import MazeDotReader
from zzz_automaton.hollow_zero.maze.MazeVisionWalk import MazeVisionWalk
from zzz_automaton.hollow_zero.MazeFight import MazeFight
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Navigation import Confirm

# =====================================================
# Combat stages of a maze: walk to the blinking dot with wasd until the fight starts, then fight.
# The dot blinks, so its distance label ("16.0m") is read with OCR instead of looking for the dot.
# MazeNavigation is imported inside WalkToEnemies: maze_navigation.py imports this module (AHK #Include cycle).
# =====================================================

class MazeCombat:
    # Red exclamation of the "threat detected" banner, shown when the enemies appear.
    THREAT_ALERT = PixelDef("0xE81010", Position.R, AspectRatio.U, "MazeCombat.THREAT_ALERT", {
        Resolution.FHD: [2415, 53, 2468, 188, Offset.NONE],
        Resolution.QHD: [3247, 70, 3318, 250, Offset.NONE]
    })

    ALERT_VARIATION = 30
    # The banner only shows for a moment, so a timer watches for it while the walk is busy turning, sidestepping or reading.
    ALERT_POLL_MS = 50
    WAIT_SLICE_MS = 25
    WALK_KEYS = ["w", "a", "s", "d"]

    # Approach
    APPROACH_TIMEOUT = 90000
    NO_DOT_GRACE = 3000
    CAMERA_SWEEPS = 4
    CAMERA_DEGREES = 90
    CAMERA_SETTLE = 1200
    MISSING_MS = 5000
    PROGRESS_METERS = 0.3
    STUCK_MS = 1000
    UNSTICK_MOVES = ["a", "d", "s", "sa", "sd", "wa", "wd"]
    UNSTICK_MIN_MS = 400
    UNSTICK_MAX_MS = 1200
    UNSTICK_MAX_SCALE = 3
    TURN_SETTLE_MS = 200
    # The dot only vanishes on arrival; lost farther than this it went off screen.
    NEAR_METERS = 6
    # The label blinks away for seconds at a time: a dot that was in view keeps being walked to, never turned away from.
    LOST_WALK_MS = 3000
    LOST_PINNED_GRACE_MS = 250
    # No new closest distance for this long counts as stuck, same as STUCK_MS but also catching walks that zigzag.
    STALL_MS = 2500
    STALL_METERS = 0.8
    # Stuck: zigzag around whatever blocks the way. Each try sidesteps (key, ms) a bit farther than the last, alternating sides
    # of the line, then pushes forward. Moving sideways barely changes the distance to a dot straight ahead, so what counts is
    # whether the push gets the dot PROBE_MIN_GAIN meters closer than where the walk got stuck.
    PROBE_STEPS = [["a", 700], ["d", 1400], ["a", 2100], ["d", 2800]]
    PROBE_PUSH_MS = 600
    PROBE_MIN_GAIN = 1.0
    PROBE_MAX_METERS = 8
    READ_RETRIES = 4
    READ_GAP_MS = 100
    # Marker out of view (clamped to the box): turn one way in big steps with the legs still until it comes back inside.
    # A marker at the bottom is a dot behind the camera, where the screen side is mirrored: the way to turn is the opposite one.
    SCAN_TURN = 40
    SCAN_TURNS = 12
    LOST_TURNS = 12
    # A marker behind the camera sits at y 960-1180 (client QHD), one in front at most 920. Enter low, leave only well above the noise.
    BEHIND_ENTER_MARGINS = 3
    BEHIND_EXIT_MARGINS = 3.5
    # A dot that looks centered but the distance keeps growing is behind the camera: turn around.
    WRONG_WAY_METERS = 1.5
    WRONG_WAY_READS = 2
    WRONG_WAY_TURNS = 2
    # Turning toward the dot: the screen spans about CAMERA_FOV_DEGREES, and only part of the angle is
    # turned each read so the next read corrects what is left.
    CAMERA_FOV_DEGREES = 100
    CAMERA_GAIN = 0.5

    # Walks that never reach the enemies restart the fight from the Esc menu; the last failed walk fails the run.
    APPROACH_ATTEMPTS = 3
    RESTART_BUTTON = PixelDef("0xFF5D00", Position.R, AspectRatio.U, "MazeCombat.RESTART_BUTTON", {
        Resolution.FHD: [1889, 1020, Offset.NONE],
        Resolution.QHD: [2546, 1371, Offset.NONE]
    })
    RESTART_VARIATION = 10
    MENU_TIMEOUT = 5000
    RESTART_BATTLE_TIMEOUT = 30000

    # Fight
    REENTRY_MS = 15000

    # Hardcoded walks for boss fights
    BOSS_ROUTES = {
        1: [
            ["w", 250]
        ],
        2: [
            ["w", 2100],
            ["wa", 2700]
        ]
    }
    # Walls stand between the spawn and this boss, and the hardcoded walk only fits one character's speed
    VISION_BOSS = 2
    VISION_ATTEMPTS = 2

    lastFightEnd = 0
    lastUnstick = ""
    fightStarted = False
    # Set by MazeNavigation after a floor goal, used by the next fight only
    route = False

    @classmethod
    def Run(cls):
        Logger.Log("+=+=+ MazeCombat.Run +=+=+", LogLevel.DEBUG)
        if cls.route is cls.BOSS_ROUTES[cls.VISION_BOSS]:
            cls.WalkByVision(cls.route)
        elif cls.route and len(cls.route):
            cls.FollowRoute(cls.route)
        elif cls.lastFightEnd and ((TickCount() - cls.lastFightEnd) < cls.REENTRY_MS):
            Logger.Log("Back on the battlefield right after a fight, fighting on.", LogLevel.DEBUG)
        else:
            cls.ApproachWithRestarts()
        cls.route = False
        result = MazeFight.Run(Team_Solo.GetCallbacks())
        cls.lastFightEnd = TickCount()
        return result

    @classmethod
    def ApproachWithRestarts(cls):
        for attempt in range(1, cls.APPROACH_ATTEMPTS + 1):
            if cls.WalkToEnemies():
                return
            if attempt == cls.APPROACH_ATTEMPTS:
                break
            Logger.Log(f"Enemies not reached: restarting the fight ({attempt}/{cls.APPROACH_ATTEMPTS - 1})", LogLevel.WARN)
            cls.RestartFight()
        raise RuntimeError(f"The enemies were not reached in {cls.APPROACH_ATTEMPTS} attempts")

    # Esc menu, Restart, then the 2-option confirmation; the fight starts over from its spawn point.
    @classmethod
    def RestartFight(cls):
        SendKey("Esc")
        if not cls.RESTART_BUTTON.Click(cls.MENU_TIMEOUT, cls.RESTART_VARIATION):
            raise RuntimeError("The Restart button of the Esc menu did not show up")
        if not Confirm.OPTIONS_2.Click(cls.MENU_TIMEOUT):
            raise RuntimeError("The confirmation of Restart did not show up")
        if not LibBattle.IsInBattle(cls.RESTART_BATTLE_TIMEOUT):
            raise RuntimeError(f"No battlefield {cls.RESTART_BATTLE_TIMEOUT} ms after restarting the fight")

    # The hardcoded walk is what is left while the vision pack is not there, or when vision did not arrive.
    @classmethod
    def WalkByVision(cls, route):
        if not MazeVisionWalk.IsReady():
            Logger.Log("Walk: the vision pack is not ready", LogLevel.WARN)
            cls.FollowRoute(route)
            return
        for _ in range(cls.VISION_ATTEMPTS):
            if MazeVisionWalk.Walk(cls.THREAT_ALERT, cls.ALERT_VARIATION):
                return
            Logger.Log("Boss not reached by vision: restarting the fight", LogLevel.WARN)
            cls.RestartFight()
        cls.FollowRoute(route)

    @classmethod
    def FollowRoute(cls, route):
        Logger.Log(f"Walk: following the hardcoded route, {len(route)} steps", LogLevel.DEBUG)
        for step in route:
            Logger.Log(f"Walk: holding {step[0]} for {step[1]} ms", LogLevel.DEBUG)
            cls.HoldKeys(step[0], step[1])

    @classmethod
    def HoldKeys(cls, keys, duration):
        for key in keys:
            Send("{" + key + " down}")
        cls.WaitUnlessFight(duration)
        for key in keys:
            Send("{" + key + " up}")

    # Sleeps in slices and returns True as soon as the threat banner watcher saw the fight start.
    @classmethod
    def WaitUnlessFight(cls, duration):
        start = TickCount()
        while (TickCount() - start) < duration:
            if cls.fightStarted:
                return True
            Sleep(min(cls.WAIT_SLICE_MS, duration - (TickCount() - start)))
        return cls.fightStarted

    @classmethod
    def WatchThreat(cls):
        if (not cls.fightStarted) and cls.THREAT_ALERT.Wait(1, cls.ALERT_VARIATION, False):
            cls.fightStarted = True

    # Checked between the pieces of a long search, where the timer cannot run.
    @classmethod
    def BannerSeen(cls):
        cls.WatchThreat()
        return cls.fightStarted

    # False only when the approach timed out; the other give-ups fight where the character stands.
    @classmethod
    def WalkToEnemies(cls):
        from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
        start = TickCount()
        lastProgress = start
        lastSweep = start
        best = 0
        seen = False
        missingSince = 0
        sweeps = 0
        lastDistance = 0
        lastSide = 1
        lostTurns = 0
        stuckCount = 0
        lastPinned = False
        scanSide = 0
        scanTurns = 0
        anchor = 0
        awayReads = 0
        wrongWays = 0
        behind = False
        bestEver = 0
        lastBestAt = start
        centerX = GetGameCenter()[0]
        deadzone = Offset.COMBAT_DEADZONE.Get()
        margin = Offset.COMBAT_PIN_MARGIN.Get()
        box = MazeDotReader.DISTANCE_AREA.Get()
        boxLeft = box.GetTopLeftCoords()[0]
        boxRight = box.GetBottomRightCoords()[0]
        boxBottom = box.GetBottomRightCoords()[1]
        watcher = cls.WatchThreat

        cls.fightStarted = False
        MazeDotReader.lastIcon = False
        SetTimer(watcher, cls.ALERT_POLL_MS)
        try:
            while (TickCount() - start) < cls.APPROACH_TIMEOUT:
                if cls.fightStarted:
                    Logger.Log("Threat banner shown, the fight started.", LogLevel.DEBUG)
                    return True
                if not MazeNavigation.IsGameActive():
                    cls.ReleaseKeys()
                    Sleep(MazeNavigation.POLL_MS)
                    continue

                reading = MazeDotReader.ReadDot()
                if (not reading) and (not LibBattle.IsInBattle(25)):
                    Logger.Log("Walk: no battlefield HUD and no dot, stopping.", LogLevel.DEBUG)
                    return True
                if not reading:
                    if seen:
                        missingSince = missingSince if missingSince else TickCount()
                        missingFor = TickCount() - missingSince
                        if (lastDistance <= cls.NEAR_METERS) and (missingFor > cls.MISSING_MS):
                            Logger.Log("The dot is gone, the fight started.", LogLevel.DEBUG)
                            return True
                        if lastPinned and (missingFor < cls.LOST_PINNED_GRACE_MS):
                            continue
                        if (lastDistance <= cls.NEAR_METERS) or ((not lastPinned) and (missingFor < cls.LOST_WALK_MS)):
                            Logger.Log(f"Walk: label not read, keeping w (missing for {missingFor} ms), OCR: {MazeDotReader.lastOcrText}", LogLevel.DEBUG)
                            cls.MoveCamera(0, deadzone)
                            continue
                        if lostTurns >= cls.LOST_TURNS:
                            Logger.Log(f"Walk: lost the dot at {lastDistance:.1f} m and turned around without finding it, fighting without walking.", LogLevel.DEBUG)
                            return True
                        cls.ReleaseKeys()
                        lostTurns += 1
                        lostSide = scanSide if scanSide else lastSide
                        Logger.Log(f"Walk: lost the dot at {lastDistance:.1f} m, turning {lostSide * cls.SCAN_TURN} degrees ({lostTurns}/{cls.LOST_TURNS}), OCR: {MazeDotReader.lastOcrText}", LogLevel.DEBUG)
                        MoveCamByDegree(lostSide * cls.SCAN_TURN)
                        cls.WaitUnlessFight(cls.TURN_SETTLE_MS)
                        lastProgress = TickCount()
                        anchor = 0
                        continue
                    cls.ReleaseKeys()
                    if (TickCount() - start) > cls.NO_DOT_GRACE:
                        if sweeps >= cls.CAMERA_SWEEPS:
                            Logger.Log("No dot anywhere, fighting without walking.", LogLevel.DEBUG)
                            return True
                        if (TickCount() - lastSweep) >= cls.CAMERA_SETTLE:
                            Logger.Log(f"Walk: no dot yet, turning the camera {cls.CAMERA_DEGREES} degrees ({sweeps + 1}/{cls.CAMERA_SWEEPS}), OCR: {MazeDotReader.lastOcrText}", LogLevel.DEBUG)
                            MoveCamByDegree(cls.CAMERA_DEGREES)
                            sweeps += 1
                            lastSweep = TickCount()
                    continue

                seen = True
                missingSince = 0
                lostTurns = 0
                # The icon can be found while its label is not read: then only the steering uses this reading.
                known = reading["distance"] > 0
                if known:
                    lastDistance = reading["distance"]
                error = reading["x"] - centerX
                atEdge = (reading["x"] <= (boxLeft + margin)) or (reading["x"] >= (boxRight - margin))
                behindMargins = cls.BEHIND_EXIT_MARGINS if behind else cls.BEHIND_ENTER_MARGINS
                behind = reading["y"] >= (boxBottom - (behindMargins * margin))
                distanceText = f"{reading['distance']:.1f} m" if known else "? m"
                pinnedText = "edge" if atEdge else ("bottom" if behind else "no")
                Logger.Log(f"Walk: dot at {distanceText}, {error} px from the center ({reading['source']} at {reading['x']},{reading['y']} in {reading['ms']} ms, label '{reading['text']}', pinned {pinnedText})", LogLevel.VERBOSE)

                if known and ((not bestEver) or (reading["distance"] < (bestEver - cls.STALL_METERS))):
                    bestEver = reading["distance"]
                    lastBestAt = TickCount()
                elif known and ((TickCount() - lastBestAt) > cls.STALL_MS):
                    stuckCount += 1
                    Logger.Log(f"Walk: no progress for {TickCount() - lastBestAt} ms at {reading['distance']:.1f} m, escaping", LogLevel.DEBUG)
                    cls.Unstuck(stuckCount)
                    bestEver = 0
                    best = 0
                    anchor = 0
                    scanSide = 0
                    scanTurns = 0
                    lostTurns = 0
                    lastPinned = False
                    lastProgress = TickCount()
                    continue

                lastPinned = atEdge or behind
                if lastPinned:
                    if not scanSide:
                        if behind:
                            scanSide = -1 if (error > 0) else 1
                        else:
                            scanSide = -1 if (error < 0) else 1
                    scanTurns += 1
                    if scanTurns > cls.SCAN_TURNS:
                        Logger.Log(f"Walk: the dot stayed out of view after {cls.SCAN_TURNS} turns, fighting without walking.", LogLevel.DEBUG)
                        return True
                    cls.ReleaseKeys()
                    Logger.Log(f"Walk: dot out of view, turning {scanSide * cls.SCAN_TURN} degrees without walking ({scanTurns}/{cls.SCAN_TURNS})", LogLevel.DEBUG)
                    MoveCamByDegree(scanSide * cls.SCAN_TURN)
                    cls.WaitUnlessFight(cls.TURN_SETTLE_MS)
                    lastProgress = TickCount()
                    lastBestAt = TickCount()
                    anchor = 0
                    continue
                scanSide = 0
                scanTurns = 0
                lastSide = -1 if (error < 0) else 1
                if not known:
                    cls.MoveCamera(error, deadzone)
                    continue

                if not anchor:
                    anchor = reading["distance"]
                    awayReads = 0
                elif reading["distance"] > (anchor + cls.WRONG_WAY_METERS):
                    awayReads += 1
                else:
                    awayReads = 0
                if (awayReads >= cls.WRONG_WAY_READS) and (wrongWays < cls.WRONG_WAY_TURNS):
                    wrongWays += 1
                    cls.ReleaseKeys()
                    Logger.Log(f"Walk: the distance grew from {anchor:.1f} to {reading['distance']:.1f} m, the dot is behind: turning around ({wrongWays}/{cls.WRONG_WAY_TURNS})", LogLevel.DEBUG)
                    MoveCamByDegree(180)
                    cls.WaitUnlessFight(cls.CAMERA_SETTLE)
                    anchor = 0
                    best = 0
                    lastProgress = TickCount()
                    continue
                cls.MoveCamera(error, deadzone)

                if (best == 0) or (reading["distance"] < (best - cls.PROGRESS_METERS)):
                    best = reading["distance"]
                    lastProgress = TickCount()
                    stuckCount = 0
                elif (TickCount() - lastProgress) > cls.STUCK_MS:
                    stuckCount += 1
                    cls.Unstuck(stuckCount)
                    best = 0
                    bestEver = 0
                    anchor = 0
                    lastProgress = TickCount()
            Logger.Log("Approach timed out.", LogLevel.WARN)
            return False
        finally:
            SetTimer(watcher, 0)
            cls.fightStarted = False
            cls.ReleaseKeys()

    # Holds w and turns the camera toward the dot when it is far from the center of the screen.
    # Strafing with a or d does not work: the camera does not follow, so a dot off to the side stays off to the side.
    @classmethod
    def MoveCamera(cls, error, deadzone):
        Send("{a up}{d up}{w down}")
        if abs(error) > deadzone:
            degrees = (error / GetGameClientSize()[0]) * cls.CAMERA_FOV_DEGREES * cls.CAMERA_GAIN
            Logger.Log(f"Walk: turning the camera {degrees:.1f} degrees", LogLevel.DEBUG)
            MoveCamByDegree(degrees)

    # Sidesteps a little farther each try, alternating sides of the line, and pushes forward after each one.
    # Succeeds as soon as the push leaves the dot PROBE_MIN_GAIN meters closer than where the walk got stuck.
    @classmethod
    def Probe(cls):
        stuckAt = cls.ReadDistanceRetry()
        if not stuckAt:
            Logger.Log("Probe: the distance cannot be read.", LogLevel.DEBUG)
            return False

        for step in cls.PROBE_STEPS:
            cls.HoldKeys(step[0], step[1])
            cls.HoldKeys("w", cls.PROBE_PUSH_MS)
            if cls.fightStarted:
                return True
            after = cls.ReadDistanceRetry()
            if (not after) or (abs(stuckAt - after) > cls.PROBE_MAX_METERS):
                Logger.Log(f"Probe: {step[0]} {step[1]} ms then w gave no usable reading ({stuckAt:.1f} -> {after if after else 0})", LogLevel.DEBUG)
                continue
            Logger.Log(f"Probe: {step[0]} {step[1]} ms then w: {stuckAt:.1f} -> {after:.1f} m", LogLevel.DEBUG)
            if (stuckAt - after) >= cls.PROBE_MIN_GAIN:
                return True
        return False

    @classmethod
    def ReadDistanceRetry(cls):
        for _ in range(cls.READ_RETRIES):
            reading = MazeDotReader.ReadDot()
            if reading and reading["distance"]:
                return reading["distance"]
            Sleep(cls.READ_GAP_MS)
        return False

    # Random wasd presses until the distance starts to drop again.
    # Each stuck in a row moves longer, so walls and railings get walked around instead of nudged.
    @classmethod
    def Unstuck(cls, stuckCount):
        cls.ReleaseKeys()
        if cls.Probe():
            return
        while True:
            keys = cls.UNSTICK_MOVES[Random(1, len(cls.UNSTICK_MOVES)) - 1]
            if keys != cls.lastUnstick:
                break
        cls.lastUnstick = keys
        duration = Random(cls.UNSTICK_MIN_MS, cls.UNSTICK_MAX_MS) * min(stuckCount, cls.UNSTICK_MAX_SCALE)
        Logger.Log(f"Stuck ({stuckCount} in a row), holding {keys} for {duration} ms", LogLevel.DEBUG)
        cls.HoldKeys(keys, duration)

    @classmethod
    def ReleaseKeys(cls):
        for key in cls.WALK_KEYS:
            Send("{" + key + " up}")
