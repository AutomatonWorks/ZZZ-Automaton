from automaton_commons.LibCommon import SendKey
from automaton_commons.screen.capture.LibScreen import Resolution
from automaton_commons.screen.input.GameInput import MouseClick, Send
from automaton_commons.screen.resolution.OffsetDef import OffsetDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.utils.hotkeys.Key import Key


# Maybe needs a different place
class Team_YSG_Combos:

    # Only Normals
    @staticmethod
    def Basic():
        MouseClick("left")
        Sleep(25)

    @staticmethod
    def BasicFor(milliseconds):
        end = TickCount() + milliseconds
        while TickCount() < end:
            LibBattle.SkipChainAttack()
            MouseClick("left")
            Sleep(25)

    @staticmethod
    def TapE():
        LibBattle.SkipChainAttack()
        SendKey(Key.SpecialAttack, 50)
        Sleep(25)

    @staticmethod
    def HoldEFor(milliseconds=1000):
        startTime = TickCount()

        Send("{" + Key.SpecialAttack + " down}")

        while (((TickCount() - startTime) < milliseconds)
               and (not Team.DPS.ActiveResource.VERDICT.Wait(25))
               and LibBattle.IsInBattle(25)):
            Sleep(250)

        Send("{" + Key.SpecialAttack + " up}")

    # The finisher takes ~2.5 s; out of Enlightened Mind the frame stays and the loop would never end
    FULL_E_TIMEOUT_MS = 6000

    @classmethod
    def FullE(cls):
        deadline = TickCount() + cls.FULL_E_TIMEOUT_MS
        Send("{" + Key.SpecialAttack + " down}")
        while (((not Team.DPS.ActiveResource.VERDICT.Wait(25)) or Team.DPS.ActiveResource.YSG_FRAME.Wait(25, 0))
               and LibBattle.IsInBattle(25) and (TickCount() < deadline)):
            Sleep(500)
        Send("{" + Key.SpecialAttack + " up}")

    # E A A A E A Q. Skipped when she never entered Enlightened Mind (an eaten Q or hold)
    @classmethod
    def UltraCombo(cls, entryWait=1250):
        cls.LogStep(f"Starting UltraCombo, entry wait {entryWait}")
        Sleep(entryWait)
        if Team.DPS.ActiveResource.YSG_FRAME.Wait(25, 0, LoggerModule.LOG_WAIT):
            Logger.Log("-- Not in Enlightened Mind after the entry wait, no combo", LogLevel.DEBUG)
            return
        cls.LogStep("first E")
        cls.TapE()
        Sleep(200)
        cls.BasicFor(3750)
        Sleep(500)
        cls.LogStep("second E")
        cls.TapE()
        Sleep(200)
        cls.BasicFor(1000)
        Sleep(200)
        cls.LogStep("Finishing")
        cls.FullE()
        cls.LogStep("Finished")

    # Where she is at each combo step, to line the log up with what she does on screen
    @staticmethod
    def LogStep(step):
        inMind = not Team.DPS.ActiveResource.YSG_FRAME.Wait(25, 0, LoggerModule.LOG_WAIT)
        full = bool(Team.DPS.ActiveResource.YSG_FULL.Wait(25, 0, LoggerModule.LOG_WAIT))
        Logger.Log(f"-- {step} | Enlightened Mind: {int(inMind)} | 6 Qingming: {int(full)}", LogLevel.DEBUG)

    # 1 Normal Rotation, Hold E 1 sec, 1 Normal Rotation, Hold E remaining
    @classmethod
    def AdvancedV1(cls):
        if not cls.YsgBarProgressionUnder(70):
            cls.Basic()
        elif not cls.YsgBarProgressionUnder(65):
            cls.HoldEFor(800)
        elif not cls.YsgBarProgressionUnder(40):
            cls.Basic()
        else:
            cls.FullE()
            return False

    # =================
    # Helper functions
    # =================

    @staticmethod
    def YsgBarProgressionUnder(percent):
        Logger.Log(f"IsYsgStateAbove {percent}% ?", LogLevel.VERBOSE)

        # Start and End X coord of SSJ YSG bar
        xCoordBarAt0 = Team.DPS.ActiveResource.VERDICT.Get().Clone().GetCoords()[0]
        xCoordBarAt100 = OffsetDef({
            Resolution.FHD: 562,
            Resolution.QHD: 749}).Get()

        barLength = xCoordBarAt100 - xCoordBarAt0
        Logger.Log(f"YSG Bar Coords: {xCoordBarAt0} to {xCoordBarAt100} Length: {barLength}", LogLevel.VERYVERBOSE)

        # Calculated pixel that needs to be reached for something to happen
        threshholdOffset = int(barLength * (percent / 100))
        newX = xCoordBarAt0 + threshholdOffset

        # Checking the pixel
        tmp = Team.DPS.ActiveResource.VERDICT.Get().Clone()
        tmp.SetCoords([newX, tmp.GetCoords()[1]])

        reached = tmp.Wait(25, 0, LoggerModule.LOG_WAIT)
        if reached:
            Logger.Log("Yes", LogLevel.VERBOSE)
            return True
        else:
            Logger.Log(f"No. YSG still over {percent}%", LogLevel.VERBOSE)
            return False
