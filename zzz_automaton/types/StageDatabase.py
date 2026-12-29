from automaton_commons.i18n.Locale import Locale
from automaton_commons.types.StageDatabaseCore import StageDatabaseCore
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.login.AccountSettings import AccountSettings
from zzz_automaton.i18n.GameNames import GameNames
from zzz_automaton.types.StageTypeDatabase import StageEntry, StageType, StageTypeDatabase
from zzz_automaton.types.State import State
from zzz_automaton.utils.battery.Burnout import Burnout


class StageDatabase(StageDatabaseCore):
    BURNOUT = "[Burnout] "
    _instances: dict = {}

    # One per game language: the names follow it, and a settings save can change it while the app runs.
    @classmethod
    def GetInstance(cls):
        language = Locale.GameLang()
        if language not in cls._instances:
            cls._instances[language] = cls()
        return cls._instances[language]

    # =========================
    # Game rules
    # =========================

    def GetEnergyStepByType(self, typeID) -> int:
        """Battery cost per run (also the minimum and rounding step)."""
        if typeID == StageType.AREA_PATROL:
            return 60
        if typeID == StageType.EXPERT_CHALLENGE:
            return 40
        return 20

    def GetBurnoutByID(self, stageID) -> bool:
        """True if the Expert Challenge stage is a burnout stage, raises if not found."""
        stageTypeDB = StageTypeDatabase.GetInstance()

        stage = self.GetByTypeAndID(stageTypeDB.GetById(StageType.EXPERT_CHALLENGE), stageID)
        if stage == "":
            raise RuntimeError(f"No stage found for StageID: {stageID}")
        return self._IsBurnout(stage)

    # =========================
    # Energy hooks (StageEnergyCore)
    # =========================

    # AHK rounds a sub-step amount UP to one run's cost, but previewing
    # a run that cannot be paid for is a lie - the manager's preview
    # guards this the same way (games/zzz/battery.py preview_for_flow).
    PreviewRoundsUp = False
    UnitsCap = 5

    def EnergyUnit(self, typeID) -> str:
        return "count" if (typeID == StageType.NOTORIOUS_HUNT) else "energy"

    def GetEnergyRange(self, typeID) -> list[int]:
        return [1, 9] if (typeID == StageType.NOTORIOUS_HUNT) else super().GetEnergyRange(typeID)

    def GetDefaultEnergy(self, typeID):
        gameState = State.GetInstance()
        return gameState.GetNotoriousRuns() if (typeID == StageType.NOTORIOUS_HUNT) else gameState.GetBattery()

    # Combat simulation runs take 1 to max_cards_per_run cards (20 each); Area Patrol
    # one disc, Expert Challenge one 40 (two on a burnout stage).
    def UnitsAdjustable(self, typeID) -> bool:
        return typeID not in (StageType.AREA_PATROL, StageType.EXPERT_CHALLENGE, StageType.NOTORIOUS_HUNT)

    def AdjustableUnits(self) -> int:
        cards = IniValidator.ValidateNumberOption(AccountSettings.Read("max_cards_per_run", 5), self.UnitsCap, 1)
        return cards if cards else self.UnitsCap

    def GetMaxUnitsPerRun(self, typeID, stageID=0) -> int:
        if (typeID == StageType.EXPERT_CHALLENGE) and stageID and self.GetBurnoutByID(stageID):
            return 2
        return 1

    # Coffee checkbox rule per type (ported from CoffeeCheckboxDefaults):
    # hidden for Notorious Hunt, present-but-disabled (special forced) for
    # Area Patrol, interactive otherwise.
    def BonusMode(self, typeID) -> str:
        if typeID == StageType.NOTORIOUS_HUNT:
            return "hidden"
        if typeID == StageType.AREA_PATROL:
            return "off"
        return "choose"

    # The coffee rounding step (Area Patrol rounds to 40, everything else to 20).
    def BonusStep(self, typeID) -> int:
        return 40 if (typeID == StageType.AREA_PATROL) else 20

    def PlainName(self, name: str) -> str:
        return name.replace(self.BURNOUT, "")

    # Area Patrol, Notorious Hunt and Expert Challenge list their newest stage first.
    def _IsDescending(self, typeID) -> bool:
        return typeID in (StageType.AREA_PATROL, StageType.NOTORIOUS_HUNT, StageType.EXPERT_CHALLENGE)

    def _ListLabel(self, stage) -> str:
        if self._IsBurnout(stage):
            return self.BURNOUT + stage.name
        return stage.name

    # Burnout stages are listed ahead of the normal ones.
    def _ListsFirst(self, stage) -> bool:
        return self._IsBurnout(stage)

    # Stage ids repeat across types, so the type is checked first
    @staticmethod
    def _IsBurnout(stage) -> bool:
        return (stage.type.id == StageType.EXPERT_CHALLENGE) and (stage.id in Burnout.LiveStages())

    # =========================
    # Data load
    # =========================

    def _Add(self, stage) -> None:
        names = GameNames.Stage(stage.type.id, stage.id)
        if names is not None:
            stage.name, stage.ocrName = names
        super()._Add(stage)

    def _LoadAllStages(self) -> None:


        # -------------------------
        # AREA PATROL
        # -------------------------
        stageTypeDB = StageTypeDatabase.GetInstance()

        sType = stageTypeDB.GetById(StageType.AREA_PATROL)
        self._Add(StageEntry(id=1, type=sType, name="Monster and Weirdo", ocrName="Weirdo", image="Discs-001"))
        self._Add(StageEntry(id=2, type=sType, name="Fist and Gun", ocrName="Fist", image="Discs-002"))
        self._Add(StageEntry(id=3, type=sType, name="Hunter and Hound", ocrName="Hound", image="Discs-003"))
        self._Add(StageEntry(id=4, type=sType, name="Tower and Cannon", ocrName="Tower", image="Discs-004"))
        self._Add(StageEntry(id=5, type=sType, name="Madman and Follower", ocrName="Madman", image="Discs-005"))
        self._Add(StageEntry(id=6, type=sType, name="Sharp Fang and Blunt Axe", ocrName="Sharp", image="Discs-006"))
        self._Add(StageEntry(id=7, type=sType, name="Hunter and Beast", ocrName="Beast", image="Discs-007"))
        self._Add(StageEntry(id=8, type=sType, name="Monster Duet", ocrName="Duet", image="Discs-008"))
        self._Add(StageEntry(id=9, type=sType, name="Gunslinger vs Guardian", ocrName="Gunslinger", image="Discs-009"))
        self._Add(StageEntry(id=10, type=sType, name="Words and Weapons", ocrName="Words", image="Discs-010"))
        self._Add(StageEntry(id=11, type=sType, name="Iron Law and Outlaws", ocrName="Iron", image="Discs-011"))
        self._Add(StageEntry(id=12, type=sType, name="Deceits and Bulwarks", ocrName="Deceits", image="Discs-012"))
        self._Add(StageEntry(id=13, type=sType, name="Dragon Taming Chariot", ocrName="Dragon", image="Discs-013"))
        self._Add(StageEntry(id=14, type=sType, name="Pilot and the Rebel Mech", ocrName="Pilot", image="Discs-014"))
        self._Add(StageEntry(id=15, type=sType, name="Swiftspine and Splitclaw", ocrName="Swiftspine", image="Discs-015"))
        self._Add(StageEntry(id=16, type=sType, name="Attendant and Bodyguard", ocrName="Attendant", image="Discs-016"))

        # -------------------------
        # BASIC MATERIAL
        # -------------------------
        sType = stageTypeDB.GetById(StageType.BASIC_MATERIAL)
        self._Add(StageEntry(id=1, type=sType, name="Investigation Specialization", shortName="Character EXP", ocrName="Investigation", image="Basic-001"))
        self._Add(StageEntry(id=2, type=sType, name="W-Engine Specialization", shortName="W-Engine EXP", ocrName="W-Engine", image="Basic-002"))
        self._Add(StageEntry(id=3, type=sType, name="Bounty Specialization", shortName="Dennies", ocrName="Bounty", image="Basic-003"))
        self._Add(StageEntry(id=4, type=sType, name="Plating Agent Specialization", shortName="Disc EXP", ocrName="Plating Agent", image="Basic-004"))

        # -------------------------
        # AGENT PROMOTION
        # -------------------------
        sType = stageTypeDB.GetById(StageType.AGENT_PROMOTION)
        self._Add(StageEntry(id=1, type=sType, name="Armorer Drill", shortName="Armorer", ocrName="Armorer", image="Promo-007"))
        self._Add(StageEntry(id=2, type=sType, name="Rupture Drill", shortName="Rupture", ocrName="Rupture", image="Promo-001"))
        self._Add(StageEntry(id=3, type=sType, name="Attack Drill", shortName="Attack", ocrName="Attack", image="Promo-002"))
        self._Add(StageEntry(id=4, type=sType, name="Stun Drill", shortName="Stun", ocrName="Stun", image="Promo-003"))
        self._Add(StageEntry(id=5, type=sType, name="Anomaly Drill", shortName="Anomaly", ocrName="Anomaly", image="Promo-004"))
        self._Add(StageEntry(id=6, type=sType, name="Support Drill", shortName="Support", ocrName="Support", image="Promo-005"))
        self._Add(StageEntry(id=7, type=sType, name="Defense Drill", shortName="Defense", ocrName="Defense", image="Promo-006"))

        # -------------------------
        # W-ENGINE MODIFICATION
        # -------------------------
        sType = stageTypeDB.GetById(StageType.WENGINE_MODIFICATION)
        self._Add(StageEntry(id=1, type=sType, name="Armorer Synergy Test", shortName="Armorer", ocrName="Armorer Synergy", image="W-Eng-007"))
        self._Add(StageEntry(id=2, type=sType, name="Rupture Resonator Test", shortName="Rupture", ocrName="Rupture Resonator", image="W-Eng-001"))
        self._Add(StageEntry(id=3, type=sType, name="Attack Polarizer Test", shortName="Attack", ocrName="Attack Polarizer", image="W-Eng-002"))
        self._Add(StageEntry(id=4, type=sType, name="Stun Diaphragm Test", shortName="Stun", ocrName="Stun Diaphragm", image="W-Eng-003"))
        self._Add(StageEntry(id=5, type=sType, name="Anomaly Magnet Test", shortName="Anomaly", ocrName="Anomaly Magnet", image="W-Eng-004"))
        self._Add(StageEntry(id=6, type=sType, name="Support Frequency Splitter Test", shortName="Support", ocrName="Support Frequency Splitter", image="W-Eng-005"))
        self._Add(StageEntry(id=7, type=sType, name="Defense Coil Test", shortName="Defense", ocrName="Defense Coil", image="W-Eng-006"))

        # -------------------------
        # AGENT SKILL
        # -------------------------
        sType = stageTypeDB.GetById(StageType.AGENT_SKILL)
        self._Add(StageEntry(id=1, type=sType, name="Light Tuning Test", shortName="Lumiflux", ocrName="Light", image="Skill-007"))
        self._Add(StageEntry(id=2, type=sType, name="Gale Test", shortName="Wind", ocrName="Gale", image="Skill-006"))
        self._Add(StageEntry(id=3, type=sType, name="Rigidity Test", shortName="Physical", ocrName="Rigidity", image="Skill-001"))
        self._Add(StageEntry(id=4, type=sType, name="Heating Test", shortName="Fire", ocrName="Heating", image="Skill-002"))
        self._Add(StageEntry(id=5, type=sType, name="Icing Test", shortName="Ice", ocrName="Icing", image="Skill-003"))
        self._Add(StageEntry(id=6, type=sType, name="Current Test", shortName="Electric", ocrName="Current", image="Skill-004"))
        self._Add(StageEntry(id=7, type=sType, name="Resonance Test", shortName="Ether", ocrName="Resonance", image="Skill-005"))

        # -------------------------
        # NOTORIOUS HUNT
        # -------------------------
        sType = stageTypeDB.GetById(StageType.NOTORIOUS_HUNT)
        self._Add(StageEntry(id=1, type=sType, name="Newborn Dead End Butcher", shortName="Dead End Butcher", ocrName="Butcher", image="NotoH-001"))
        self._Add(StageEntry(id=2, type=sType, name="Unknown Corruption Complex", shortName="Corruption Complex", ocrName="Corruption", image="NotoH-002"))
        self._Add(StageEntry(id=3, type=sType, name="Twin Marionettes", shortName="Marionettes", ocrName="Marionettes", image="NotoH-003"))
        self._Add(StageEntry(id=4, type=sType, name="Corrupted Overlord - Pompey", shortName="Pompey", ocrName="Pompey", image="NotoH-004"))
        self._Add(StageEntry(id=5, type=sType, name="Sacrifice - Bringer", shortName="Bringer", ocrName="Bringer", image="NotoH-005"))
        self._Add(StageEntry(id=6, type=sType, name="Miasma Priest", shortName="Miasma Priest", ocrName="Priest", image="NotoH-006"))
        self._Add(StageEntry(id=7, type=sType, name="Wandering Hunter", shortName="Wandering Hunter", ocrName="Wandering", image="NotoH-007"))
        self._Add(StageEntry(id=8, type=sType, name="Ye Shiyuan the Thrall", shortName="The Thrall", ocrName="Thrall", image="NotoH-008"))
        self._Add(StageEntry(id=9, type=sType, name="Sanguine Sweeper", shortName="Sanguine Sweeper", ocrName="Sweeper", image="NotoH-009"))
        self._Add(StageEntry(id=10, type=sType, name="Girtablullu", shortName="Girtablullu", ocrName="Girtablullu", image="NotoH-010"))
        self._Add(StageEntry(id=11, type=sType, name="Kusarikku", shortName="Kusarikku", ocrName="Kusarikku", image="NotoH-011"))
        self._Add(StageEntry(id=12, type=sType, name="Newborn Chain", shortName="Newborn Chain", ocrName="Chain", image="NotoH-012"))

        # -------------------------
        # EXPERT CHALLENGE
        # -------------------------
        sType = stageTypeDB.GetById(StageType.EXPERT_CHALLENGE)
        self._Add(StageEntry(id=1, type=sType, name="Notorious - Dullahan", shortName="Dullahan", ocrName="Dullahan", image="ExpCh-001"))
        self._Add(StageEntry(id=2, type=sType, name="Troublemaker - Wanted Enforcer", shortName="Wanted Enforcer", ocrName="Troublemaker", image="ExpCh-002"))
        self._Add(StageEntry(id=3, type=sType, name="Notorious - Armored Hati", shortName="Hati", ocrName="Armored", image="ExpCh-003"))
        self._Add(StageEntry(id=4, type=sType, name="Hans - Energized", shortName="Hans", ocrName="Hans", image="ExpCh-004"))
        self._Add(StageEntry(id=5, type=sType, name="Typhon Slugger", shortName="Slugger", ocrName="Typhon", image="ExpCh-005"))
        self._Add(StageEntry(id=6, type=sType, name="Rampant Brute", shortName="Brute", ocrName="Rampant", image="ExpCh-006"))
        self._Add(StageEntry(id=7, type=sType, name="Doppelganger - Jane", shortName="Jane", ocrName="Doppelganger", image="ExpCh-007"))
        self._Add(StageEntry(id=8, type=sType, name="Thracian", shortName="Thracian", ocrName="Thracian", image="ExpCh-008"))
        self._Add(StageEntry(id=9, type=sType, name="Lumberjack", shortName="Lumberjack", ocrName="Lumberjack", image="ExpCh-009"))
        self._Add(StageEntry(id=10, type=sType, name="Miasma Ravager - Avarus", shortName="Avarus", ocrName="Ravager", image="ExpCh-010"))
        self._Add(StageEntry(id=11, type=sType, name="Sacrifice - Heretic Jester", shortName="Heretic Jester", ocrName="Heretic", image="ExpCh-011"))
        self._Add(StageEntry(id=12, type=sType, name="Miasmic Komano Manato", shortName="Manato", ocrName="Komano", image="ExpCh-012"))
        self._Add(StageEntry(id=13, type=sType, name="Miasma Walker Scorpse", shortName="Scorpse", ocrName="Walker", image="ExpCh-013"))
        self._Add(StageEntry(id=14, type=sType, name="Sacrifice - Covenant Guardian", shortName="Covenant Guardian", ocrName="Covenant", image="ExpCh-014"))
        self._Add(StageEntry(id=15, type=sType, name="Airspace Sentinel", shortName="Airspace Sentinel", ocrName="Airspace", image="ExpCh-015"))
        self._Add(StageEntry(id=16, type=sType, name="Conqueror", shortName="Conqueror", ocrName="Conqueror", image="ExpCh-016"))
        self._Add(StageEntry(id=17, type=sType, name="Rewritten - Blasphemer", shortName="Rewritten", ocrName="Rewritten", image="ExpCh-017"))

        # -------------------------
        # EXPERT CHALLENGE
        # -------------------------
        self._Add(StageEntry(id=-1, type=StageEntry(id=-1, name="Unidentified Enemy"), name="Unidentified Commission"))
