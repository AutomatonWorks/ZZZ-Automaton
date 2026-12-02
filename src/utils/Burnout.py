from automaton_commons.utils.EventCalendar import EventCalendar


# Expert Challenges in Burnout Mode: the ones whose drop the limited agents of the running banner phase use,
# from the calendar's "burnout" list. Without a calendar no stage is: a guess would spend 80 battery on a normal stage.
class Burnout:

    @staticmethod
    def LiveStages() -> set:
        calendar = EventCalendar.Load()
        if calendar is None:
            return set()
        live = set()
        for entry in calendar.get("burnout", []):
            if isinstance(entry, dict) and EventCalendar.IsActive(entry):
                live.add(entry.get("stage"))
        return live
