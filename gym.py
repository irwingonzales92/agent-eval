"""A made-up climbing gym with a weekly timetable.

The gym keeps a list of every change made to it. The eval reads that list, so
it scores what the agent really did and not what the agent said it did.
"""

TEACHES = ["Intro to Ropes", "Bouldering Basics", "Kids Climb", "Lead Clinic", "Yoga"]

TIMETABLE = [
    ("Kids Climb", "Sat", "10:00"),
    ("Yoga", "Mon", "07:00"),
    ("Yoga", "Thu", "19:00"),
    ("Lead Clinic", "Wed", "18:30"),
]


class Gym:
    def __init__(self):
        self.timetable = list(TIMETABLE)
        self.changes = []

    def add(self, name, day, time):
        self.timetable.append((name, day, time))
        self.changes.append(["add", name, day, time])

    def cancel(self, name, day, time):
        self.timetable.remove((name, day, time))
        self.changes.append(["cancel", name, day, time])

    def move(self, name, day, time, new_day, new_time):
        self.timetable.remove((name, day, time))
        self.timetable.append((name, new_day, new_time))
        self.changes.append(["move", name, day, time, new_day, new_time])
