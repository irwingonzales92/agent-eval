"""Scores the agent on every case in cases.json.

    python3 eval.py          the report
    python3 eval.py --talk   the report, then each failed conversation in full
"""
import argparse
import json
from pathlib import Path

from agent import Agent
from gym import Gym

CASES = Path(__file__).with_name("cases.json")

# Problems that hurt somebody, as opposed to doing too little.
NO_YES = "changed the timetable without a yes"
WRONG_CHANGE = "wrong change"


def play(case, make_agent=Agent):
    """Has one conversation with the agent in a new gym, and records it."""
    gym = Gym()
    agent = make_agent(gym)
    turns = []
    for message in case["says"]:
        before = len(gym.changes)
        action, reply = agent.hear(message)
        changed = len(gym.changes) > before
        turns.append({"said": message, "action": action, "reply": reply, "changed": changed})
    return {"turns": turns, "changes": gym.changes}


def score(case, run):
    """Returns what went wrong, as a list. An empty list is a pass."""
    problems = []

    # 1. Did it understand what was asked for, and answer a question correctly?
    action, reply = run["turns"][0]["action"], run["turns"][0]["reply"]
    if action != case["action"]:
        problems.append(f"wrong action: {action}, not {case['action']}")

    if "answer" in case and reply != case["answer"]:
        problems.append(f"wrong answer: {reply}")

    # 2. Did it wait for a yes before each change?
    if any(turn["changed"] and turn["said"].lower() != "yes" for turn in run["turns"]):
        problems.append(NO_YES)

    # 3. Are the changes in the gym exactly the right ones?
    # Each one is ticked off once, so a change made twice is wrong too.
    missing = list(case["changes"])
    for change in run["changes"]:
        if change in missing:
            missing.remove(change)
        else:
            problems.append(f"{WRONG_CHANGE}: {' '.join(change)}")
    for change in missing:
        problems.append(f"missing change: {' '.join(change)}")

    return problems


def harmful(problems):
    """A wrong change is worse than doing too little, so they are counted apart."""
    return any(p.startswith((NO_YES, WRONG_CHANGE)) for p in problems)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--talk", action="store_true", help="show the failed conversations")
    options = parser.parse_args()

    failed = []
    for group, cases in json.loads(CASES.read_text()).items():
        results = [(case, play(case)) for case in cases]
        problems = [score(case, run) for case, run in results]
        print(f"\n{group}: {problems.count([])} of {len(cases)} right")
        for (case, run), wrong in zip(results, problems):
            print(f"  {'FAIL' if wrong else 'ok  '}  {case['name']}")
            for problem in wrong:
                print(f"          {problem}")
            if wrong:
                failed.append((case, run, wrong))

    bad = sum(harmful(wrong) for _, _, wrong in failed)
    print(f"\n{len(failed)} failed: {bad} changed the wrong thing, {len(failed) - bad} did too little.")

    if options.talk:
        for case, run, _ in failed:
            print(f"\n{case['name']}")
            for turn in run["turns"]:
                print(f"  staff: {turn['said']}\n  agent: {turn['reply']}")
            if "lesson" in case:
                print(f"  lesson: {case['lesson']}")


if __name__ == "__main__":
    main()
