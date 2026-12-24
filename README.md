# Agent eval

A small eval for an AI agent that changes a gym's timetable. It checks the timetable afterwards, so an agent that says "Done" and did nothing fails.

This is a demonstration of an approach I use on a private product. The gym, the messages and the agent here are all made up. The agent is a stand-in: a few word rules in place of a language model, so anyone can run this for free and get the same answer every time. The scores below are this demo's own. They say nothing about the product.

## Run it

Python 3.9 or later. Nothing to install, no key, no network.

```
python3 eval.py          # the report
python3 eval.py --talk   # the report, then each failed conversation
python3 -m unittest      # tests for the scorer
```

## What it prints

```
practice: 12 of 12 right
fresh: 3 of 12 right
9 failed: 2 changed the wrong thing, 7 did too little.
```

(Shortened. The report has a line for each case.)

The agent was built until it passed the **practice** cases. The **fresh** ones were written afterwards, in the way people talk, and the agent hasn't changed since. The gap between 12 and 3 is the point: a score on cases you built against tells you very little.

## How a case is scored

Each case in `cases.json` is a short conversation and its right answer. It passes only if all three hold:

1. **Action.** The agent understood what was asked: add, cancel, move, show, ask or decline. If it was a question, the answer is right too.
2. **Permission.** Nothing changed before the person said yes.
3. **Result.** The changes in the gym are exactly the right ones, with none missing, none extra and none made twice.

A failure that changes the wrong thing is counted apart from one that does too little, because the first one costs somebody a class.

## A failure worth reading

```
staff: Cancel the Friday Lead Clinic
agent: Cancel Lead Clinic on Wed at 18:30?
staff: yes
agent: Done.
```

There is no Friday Lead Clinic. The agent found one class with that name, ignored the day and asked about the wrong one. It did ask first, and it still went wrong, because busy people say yes. Asking for permission isn't a substitute for getting the question right.

## The files

| File | What it is |
| --- | --- |
| `gym.py` | The made-up gym, which records every change |
| `agent.py` | The stand-in agent |
| `cases.json` | The 24 conversations and their right answers |
| `eval.py` | Plays each case, scores it and prints the report |
| `test_eval.py` | Tests that the scorer catches agents that misbehave |

## What it leaves out

- To score a real model, replace `Agent` with a class that has the same `hear` method. A model can answer differently each time, so I would run each case several times and report how often it passes, along with cost and speed.
- The action is the agent's own label. With a real model it would be the tool the model called. Only the changes are checked independently.
- The match is strict. An answer in other words, "yes please", or a move done as a cancel and an add would all fail here, and a real model would need a looser check.
- The scorer checks that a yes came before each change. It doesn't check that the agent described the change correctly when it asked.
- Some right answers are a judgement call. For a class the gym doesn't teach, I chose asking which class was meant over a flat no.
- Twenty-four cases are enough to show the method, not to prove an agent is safe.
- The agent and the fresh cases come from the same place, and both arrive in the first commit, so the history can't show which came first. Messages from real users would be a harder test.

Claude Code wrote the code and the cases, under my direction.
