---
title: Does knowing an opponent's habits help?
date: 2026-12-21
study: engine
verdict: mixed
short: +7 points, then -8 when the opponent switches
---
# Does knowing an opponent's habits help?

**Question.** One opponent prefers one wing. We trained a copy of the network on its games, then had it switch wings.

**Pass rule, written before running.** At least 3 points better, interval above 0 (E4).

**Result.** +7.2 points [2.8, 11.9] while the habit held. -7.6 [-11.9, -3.3] once it switched. Knowledge of habits is worth about as much as it costs when it goes out of date.

**Files.** `studies/engine/habits.py`, `results/habits.log`
