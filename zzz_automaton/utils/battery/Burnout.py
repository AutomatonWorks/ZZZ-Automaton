import os
import time

from automaton_commons.utils.calendar.EventCalendar import EventCalendar
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.storage.FileHelper import FileHelper


# Expert Challenges in Burnout Mode: the ones whose drop the limited agents of the running banner phase use,
# from the calendar's "burnout" list. Without a calendar no stage is: a guess would spend 80 battery on a normal stage.
class Burnout:
    # A stage list asks once per stage, so the answer is kept until the minute (when phases change) or the calendar
    # file (CalendarUpdate replaces it after startup reads) changes
    _cachedKey = None
    _cached = set()

    @classmethod
    def LiveStages(cls) -> set:
        key = (cls._CalendarStamp(), int(time.time() // 60))
        if key == cls._cachedKey:
            return cls._cached
        cls._cached = cls._ReadLiveStages()
        cls._cachedKey = key
        Logger.Log(f"Burnout stages: {sorted(cls._cached)}", LogLevel.VERBOSE)
        return cls._cached

    @classmethod
    def ForgetCached(cls) -> None:
        cls._cachedKey = None

    @staticmethod
    def _CalendarStamp() -> int:
        try:
            return os.stat(FileHelper.GetCalendarFileLocation()).st_mtime_ns
        except OSError:
            return 0

    @staticmethod
    def _ReadLiveStages() -> set:
        calendar = EventCalendar.Load()
        if calendar is None:
            return set()
        live = set()
        for entry in calendar.get("burnout", []):
            if isinstance(entry, dict) and EventCalendar.IsActive(entry):
                live.add(entry.get("stage"))
        return live
