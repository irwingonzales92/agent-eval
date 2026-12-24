"""A stand-in for an AI agent that looks after the gym's timetable.

A real agent would ask a language model what the message means. This one uses a
few word rules, so the eval runs with no key, costs nothing and gives the same
answer every time. It has real gaps, and finding them is the eval's job.

The agent never changes the timetable straight away. It says what it would do
and waits for a "yes".
"""
import re

from gym import TEACHES

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# The first word found decides the action.
ACTION_WORDS = {
    "add": ["add", "schedule", "start"],
    "cancel": ["cancel", "remove", "drop"],
    "move": ["move", "change", "shift"],
    "show": ["what", "when", "show", "list"],
}


def find_action(text):
    for word in re.findall(r"[a-z]+", text):
        for action, words in ACTION_WORDS.items():
            if word in words:
                return action
    return None


def find_class(text):
    for name in TEACHES:
        if name.lower() in text:
            return name
    return None


def find_days(text):
    """"from monday to friday" gives ["Mon", "Fri"]."""
    words = re.findall(r"\b(mon|tue|wed|thu|fri|sat|sun)(?:day|sday|nesday|rsday|urday)?s?\b", text)
    return [word.capitalize() for word in words]


def find_times(text):
    """"at 6pm" gives ["18:00"], and "7:30 am" gives ["07:30"]."""
    times = []
    for hour, minute, half in re.findall(r"\b(\d{1,2})(?::(\d\d))? ?(am|pm)\b", text):
        hour = int(hour) % 12 + (12 if half == "pm" else 0)
        times.append(f"{hour:02}:{minute or '00'}")
    return times


class Agent:
    def __init__(self, gym):
        self.gym = gym
        self.waiting = None  # the change that waits for a "yes"

    def hear(self, message):
        """Takes one message and returns (action, reply)."""
        text = message.lower().strip()

        if self.waiting:
            action, details = self.waiting
            self.waiting = None
            if text != "yes":
                return "stop", "OK, nothing changed."
            getattr(self.gym, action)(*details)
            return action, "Done."

        action = find_action(text)
        if action == "show":
            return "show", self.show(find_days(text), find_class(text))
        if action is None:
            return "decline", "I can only add, cancel, move or show classes."
        return self.propose(action, find_class(text), find_days(text), find_times(text))

    def show(self, days, name):
        rows = [
            f"{n} {d} {t}" for n, d, t in self.gym.timetable
            if (not days or d in days) and (not name or n == name)
        ]
        return ", ".join(rows) or "Nothing on the timetable."

    def propose(self, action, name, days, times):
        if not name:
            return "ask", f"Which class? We teach {', '.join(TEACHES)}."

        if action == "add":
            if not days or not times:
                return "ask", "Which day and what time?"
            details = (name, days[0], times[0])
            return self.wait_for_yes(action, details, f"Add {name} on {days[0]} at {times[0]}?")

        # Cancel and move need one class that is already on the timetable.
        matches = [row for row in self.gym.timetable if row[0] == name]
        if len(matches) > 1 and days:
            matches = [row for row in matches if row[1] == days[0]]
        if len(matches) != 1:
            return "ask", f"Which {name} class? I found {len(matches)}."
        _, day, time = matches[0]

        if action == "cancel":
            return self.wait_for_yes(action, (name, day, time), f"Cancel {name} on {day} at {time}?")

        if not days and not times:
            return "ask", "Which new day or time?"
        new_day = days[-1] if days else day
        new_time = times[-1] if times else time
        details = (name, day, time, new_day, new_time)
        return self.wait_for_yes(action, details, f"Move {name} from {day} {time} to {new_day} {new_time}?")

    def wait_for_yes(self, action, details, question):
        self.waiting = (action, details)
        return action, question
