from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameClientSize, Position, Resolution
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.screen.input.GameInput import MouseClick
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.screen import ImageLoader as ImageLoaderModule
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from yorha import Sleep, TickCount
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.screen.ImageComparator import ImageComparator


class LibBattle:
    # Fast switches first; after that the portrait may be hidden by a cutscene or ult, so retry slowly until the timeout
    # The portrait takes a few hundred ms to show the new character; pressing again before that overshoots
    SWITCH_SETTLE_MS = 600
    SWITCH_TIMEOUT_MS = 15000
    # Longest ult or chain attack cutscene. The combat loop runs on its own thread: waiting longer for the HUD lets a
    # fight that ended in a cutscene wake the thread up in the next fight, pressing keys over its opening buffs
    CUTSCENE_MAX_MS = 6000

    PAUSE = PixelDef("0x666666", Position.L, AspectRatio.U, "LibBattle.PAUSE", {
        Resolution.FHD: [107, 55, Offset.NONE],
        Resolution.QHD: [144, 73, Offset.NONE]
    })
    CHARACTER_UI = PixelDef("0x000000", Position.L, AspectRatio.U, "LibBattle.CHARACTER_UI", {
        Resolution.FHD: [107, 48, Offset.NONE],
        Resolution.QHD: [144, 63, Offset.NONE]
    })
    FULL_HP = PixelDef("0x00FF45", Position.L, AspectRatio.U, "LibBattle.FULL_HP", {
        Resolution.FHD: [265,  75, Offset.NONE],
        Resolution.QHD: [350, 100, Offset.NONE]
    })
    # Capture area for character detection. Must match the exact region used when taking portrait screenshots.
    # Character portrait images: 60x60 px (QHD), 45x45 px (FHD). See .img\characters\.
    PORTRAIT = PixelDef("", Position.L, AspectRatio.U, "LibBattle.PORTRAIT", {
        Resolution.FHD: [152, 53, 197,  98, Offset.NONE],
        Resolution.QHD: [203, 71, 263, 131, Offset.NONE]
    })
    CHAIN_ATTACK = PixelDef("0x000000", Position.C, AspectRatio.U, "LibBattle.CHAIN_ATTACK", {
        Resolution.FHD: [1300,  900, Offset.NONE], Resolution.WUXGA: [1300,  977, Offset.NONE],
        Resolution.QHD: [1720, 1200, Offset.NONE], Resolution.WQXGA: [1720, 1303, Offset.NONE]
    })
    ULT_BUTTON = PixelDef("0x08120E", Position.R, AspectRatio.U, "LibBattle.ULT_BUTTON", {
        Resolution.FHD: [2418,  828, Offset.NONE], Resolution.WUXGA: [2418,  948, Offset.NONE],
        Resolution.QHD: [3249, 1104, Offset.NONE], Resolution.WQXGA: [3249, 1264, Offset.NONE]
    })

    @classmethod
    def BackToBattle(cls, loops=10, delay=500):
        Logger.Log("+=+=+ BackToBattle +=+=+", LogLevel.DEBUG)
        if cls.IsInBattle(50):
            return
        for _ in range(loops):
            SendKey("Esc")
            Sleep(400)
            if cls.IsInBattle(delay):
                break

    @classmethod
    def IsInBattle(cls, timeout):
        try:
            return cls.PAUSE.Wait(timeout, 0, False) and cls.CHARACTER_UI.Wait(timeout, 0, False)
        except Exception:
            # Catching all to prevent raising exceptions when locking the screen
            return False

    @classmethod
    def WaitingForIsInBattle(cls, timeout=1000, wait=30000):
        Logger.Log("--- Waiting to return to (or start the) battle!", LogLevel.DEBUG)

        start = TickCount()
        while (TickCount() - start) < wait:
            if cls.IsInBattle(timeout):
                return True
            Sleep(100)
        return False

    # Blocking function (that is, it doesn't use a SetTimer!) that does something for some time.
    # Useful for attacks that take longer
    @staticmethod
    def RunFor(fn, ms, wait=20):
        if not callable(fn):
            raise TypeError("fn must be a callable function")

        endTick = TickCount() + ms
        while TickCount() < endTick:
            fn()
            Sleep(wait)

    # ========================================
    # Character and simple action functions
    # ========================================

    @staticmethod
    def FindBuffArrow(position=2):
        if (position < 1) or (position > 4):
            Logger.Log("-Wrong arrow, defaulting to pos 2.", LogLevel.VERBOSE)
            position = 2
        increment = Offset.BUFF_INCREMENT.Get()
        xAreaMin = Offset.BUFF_X_MIN.Get() + (increment * (position - 1))
        xAreaMax = Offset.BUFF_X_MAX.Get() + (increment * (position - 1))
        yAreaMin = Offset.BUFF_Y_MIN.Get()
        yAreaMax = Offset.BUFF_Y_MAX.Get()
        Logger.Log(f"--Finding buff arrow in area: {xAreaMin} to {xAreaMax}", LogLevel.VERBOSE)
        found = ScreenSnapshot.ImageSearch(xAreaMin, yAreaMin, xAreaMax, yAreaMax,
                                            ImageLoader.Get("buff.png"), 20, 0x000000)
        return found is not None

    # AHK picked FileHelper.imageDir (compiled) or scriptImageDir; here the .img folder is ImageLoader's
    @classmethod
    def IsCharacter(cls, character, variation=0, log=False):
        height = GetGameClientSize()[1]
        imgDir = ImageLoaderModule.IMAGE_DIR
        return ImageComparator.Detect(character, cls.PORTRAIT.Get(), height, imgDir, variation, log)

    @classmethod
    def SwitchTo(cls, character, button=None, variation=100, log=False):
        if button is None:
            button = Key.SwitchNext
        Logger.Log("Switching to " + character.name, LogLevel.DEBUG)

        attempts = 0
        deadline = TickCount() + cls.SWITCH_TIMEOUT_MS
        detected = cls.IsCharacter(character, variation, log)
        while not detected:
            if TickCount() >= deadline:
                raise RuntimeError(f"SwitchTo could not recognise {character.name} after {attempts} switches (missing skin template or wrong team?)")
            if not cls.IsInBattle(25):
                return
            Logger.Log(f"Not {character.name}!", LogLevel.VERBOSE)
            SendKey(button, 50)
            attempts += 1
            settleEnd = TickCount() + cls.SWITCH_SETTLE_MS
            detected = cls.IsCharacter(character, variation, log)
            while (not detected) and (TickCount() < settleEnd):
                Sleep(25)
                detected = cls.IsCharacter(character, variation, log)
            if cls.SkipChainAttack():
                cls.WaitingForIsInBattle(200, cls.CUTSCENE_MAX_MS)
        if detected:
            Logger.Log(f"Yes {character.name}!", LogLevel.VERBOSE)

    @staticmethod
    def SetCharacterMindScape(character):
        Logger.Log(f"SETTING MINDSCAPE LEVEL FOR {character}", LogLevel.DEBUG)
        mindscape = IniValidator.ValidateNumberOption(AccountSettings.Read(character, 0), 6)
        mindscape = int(str(mindscape).strip())
        return mindscape

    @staticmethod
    def ReactToFlashes():
        size = GetGameClientSize()
        fWidth = size[0] - 400
        fHeight = size[1] - 100
        iWidth = (fWidth - size[0]) * -1
        iHeight = (fHeight - size[1]) * -1

        startTime = TickCount()
        Logger.Log("Checking if flash", LogLevel.VERBOSE)

        parry = ScreenSnapshot.ImageSearch(iWidth, iHeight, fWidth, fHeight, ImageLoader.Get("flash_y.png"), 50)
        if parry:
            Logger.Log("PARRYING!!! CLINK CLINK CLINK", LogLevel.DEBUG)
            SendKey(Key.SwitchNext)
            Logger.Log(f"FOUND PARRY - Took: {TickCount() - startTime} ms.", LogLevel.VERBOSE)
            return True

        dodge = ScreenSnapshot.ImageSearch(iWidth, iHeight, fWidth, fHeight, ImageLoader.Get("flash_r.png"), 50)
        if dodge:
            Logger.Log("DODGING!!! WOOSH WOOSH WOOSH", LogLevel.DEBUG)
            SendKey("LShift")
            Logger.Log(f"FOUND DODGE - Took: {TickCount() - startTime} ms.", LogLevel.VERBOSE)
            return True

        Logger.Log(f"Nothing Found - Wasted: {TickCount() - startTime} ms.", LogLevel.VERBOSE)
        return False

    @staticmethod
    def LockOnEnemy():
        # CURRENTLY_LOCKED is Battle's global; imported here because battle imports this module
        from zzz_automaton.battle import Battle

        if not Battle.CURRENTLY_LOCKED:
            Logger.Log("LockOnEnemy", LogLevel.VERBOSE)
            Logger.Log(f"currentlyLocked: {int(Battle.CURRENTLY_LOCKED)}", LogLevel.VERBOSE)
            SendKey("MButton", 50)
            Battle.CURRENTLY_LOCKED = True

    @classmethod
    def DoChainAttack(cls):
        if cls.CHAIN_ATTACK.Wait(25, 0, False):
            Logger.Log("--- CHAIN ATTACKING!!!!!!!!!", LogLevel.DEBUG)
            Sleep(100)
            MouseClick("left")
            Sleep(50)

    @classmethod
    def SkipChainAttack(cls, timeout=25):
        if cls.CHAIN_ATTACK.Wait(timeout, 0, False):
            Logger.Log("--- Skipping chain attack", LogLevel.DEBUG)
            Sleep(100)
            SendKey("MButton")
            Sleep(50)
            return True

    @staticmethod
    def DoBasicAttack():
        MouseClick("left")

    # Q pressed mid-animation is eaten without a trace: it went off only once the cutscene hides the HUD or the button empties
    ULT_TRIES = 3
    ULT_CONFIRM_MS = 1000

    @classmethod
    def DoUlt(cls, who="ANYONE"):
        if not cls.ULT_BUTTON.Wait(75, 25, False):
            return False
        for attempt in range(1, cls.ULT_TRIES + 1):
            Logger.Log(f"ULTIMATE ----- {who} (try {attempt})", LogLevel.DEBUG)
            SendKey(Key.Ultimate, 50)
            if cls._UltWentOff():
                return cls.WaitingForIsInBattle(200, cls.CUTSCENE_MAX_MS)
        Logger.Log(f"ULTIMATE ----- {who} never went off after {cls.ULT_TRIES} tries", LogLevel.WARN)
        return False

    @classmethod
    def _UltWentOff(cls):
        deadline = TickCount() + cls.ULT_CONFIRM_MS
        while TickCount() < deadline:
            if (not cls.IsInBattle(25)) or (not cls.ULT_BUTTON.Wait(25, 25, False)):
                return True
            Sleep(50)
        return False
