from automaton_commons.LibCommon import SendKey
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.utils.hotkeys.Key import Key


class Team__Buffs(LibBattle):

    @classmethod
    def DoYuzuhaBuff(cls):
        Logger.Log("YUZUHA BUFF CHECK ----- YUZUHA", LogLevel.VERBOSE)
        if cls.DoUlt():
            Logger.Log("ULTING ----- YUZUHA", LogLevel.DEBUG)
        elif Team.Energy.Check(Team.ON_FIELD) and cls.IsCharacter(Team.SUPPORT.YUZUHA):
            Logger.Log("SKILL ----- YUZUHA", LogLevel.DEBUG)
            Sleep(250)
            SendKey(Key.SpecialAttack, 75)
            Sleep(100)
            SendKey(Key.SwitchNext, 50)
        else:
            Logger.Log("No energy or can't ult ----- YUZUHA", LogLevel.DEBUG)
        Sleep(50)

    @classmethod
    def DoAstraBuff(cls):
        Logger.Log("ASTRA BUFF CHECK ----- ASTRA", LogLevel.VERBOSE)
        if cls.DoUlt():
            Logger.Log("ULTING ----- ASTRA", LogLevel.DEBUG)
        elif Team.SUPPORT.ActiveResource.ASTRA.Wait(100) and cls.IsCharacter(Team.SUPPORT.ASTRA):
            Logger.Log("SKILL ----- ASTRA", LogLevel.DEBUG)
            Sleep(250)
            SendKey(Key.SpecialAttack, 50)
            Sleep(1100)
            SendKey(Key.SwitchNext, 50)
            Sleep(50)

        else:
            Logger.Log("No energy or can't ult ----- ASTRA", LogLevel.DEBUG)

    @classmethod
    def DoLuciaBuff(cls, autoAttack):
        Logger.Log("LUCIA BUFF CHECK ----- LUCIA", LogLevel.VERBOSE)
        if cls.DoUlt():
            Logger.Log("ULTING ----- LUCIA", LogLevel.DEBUG)
        elif cls.IsCharacter(Team.SUPPORT.LUCIA):
            while Team.Energy.Check(Team.ON_FIELD):
                Logger.Log("SKILL ----- LUCIA", LogLevel.DEBUG)
                Sleep(250)
                SendKey(Key.SpecialAttack, 75)
                Sleep(100)
            if autoAttack and ((not Team.SUPPORT.ActiveResource.VEIL_75.Wait(50)) or (not Team.SUPPORT.ActiveResource.VEIL_100.Wait(50))):
                Logger.Log("Doing basics for some time ----- LUCIA", LogLevel.DEBUG)
                Sleep(50)
                cls.RunFor(cls.DoBasicAttack, 4000)
        Sleep(50)

    @classmethod
    def DoZhaoBuff(cls):
        Logger.Log("ZHAO BUFF CHECK ----- ZHAO", LogLevel.VERBOSE)
        if cls.DoUlt("ZHAO"):
            return
        elif cls.IsCharacter(Team.SUPPORT.ZHAO):
            if Team.Energy.Check(Team.ON_FIELD):
                Logger.Log("SKILL ----- ZHAO", LogLevel.DEBUG)
                while Team.Energy.Check(Team.ON_FIELD):
                    SendKey(Key.SpecialAttack, 50)
                    Sleep(200)
            elif (not Team.SUPPORT.ActiveResource.VEIL_75.Wait(50)) or (not Team.SUPPORT.ActiveResource.VEIL_100.Wait(50)):
                Logger.Log("Doing basics for some time ----- ZHAO", LogLevel.DEBUG)
                Sleep(50)
                cls.RunFor(cls.DoBasicAttack, 4000)
        else:
            Logger.Log("No energy or can't ult ----- ZHAO", LogLevel.DEBUG)

    @classmethod
    def DoZhaoBuffV2(cls, useUlt=True):
        Logger.Log("V2 ZHAO BUFF CHECK ----- ZHAO", LogLevel.VERBOSE)
        if useUlt and cls.DoUlt("ZHAO"):
            return
        while Team.Energy.Check(Team.ON_FIELD):
            Logger.Log("SKILL ----- ZHAO", LogLevel.DEBUG)
            SendKey(Key.SpecialAttack)
            Sleep(100)

    @classmethod
    def DoSunnaBuff(cls):
        Logger.Log("SUNNA BUFF CHECK ----- SUNNA", LogLevel.VERBOSE)
        if Team.Energy.Check(Team.ON_FIELD) and cls.IsCharacter(Team.SUPPORT.SUNNA):
            if Team.Energy.Check(Team.ON_FIELD):
                SendKey(Key.SpecialAttack, 700)
                Sleep(100)
            Sleep(1200)
            if not cls.IsInBattle(25):
                cls.SkipChainAttack(2000)
        else:
            Logger.Log("No energy or can't ult ----- SUNNA", LogLevel.DEBUG)

    @classmethod
    def DoSunnaBuffV2(cls, useUlt=True):
        Logger.Log("V2 SUNNA BUFF CHECK ----- SUNNA", LogLevel.VERBOSE)

        # Ult first if possible
        if useUlt:
            cls.DoUlt("SUNNA")

        if Team.Energy.Check(Team.ON_FIELD):
            Logger.Log("SKILL ----- SUNNA", LogLevel.DEBUG)

            # Spam E until she starts her E
            while Team.Energy.Check(Team.ON_FIELD):
                SendKey(Key.SpecialAttack, 50)
                Sleep(100)
            Sleep(1300)
            if not cls.IsInBattle(25):
                cls.SkipChainAttack(2000)

        # if necessary press E to finish her Skill cast
        if (not Team.Energy.Check(Team.ON_FIELD)) and (not Team.Energy.Check(Team.ON_FIELD, False)):
            SendKey(Key.SpecialAttack, 50)
            Sleep(100)

        Sleep(1700)
