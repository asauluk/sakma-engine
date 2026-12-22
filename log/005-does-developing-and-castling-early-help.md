---
title: Does developing and castling early help?
date: 2026-12-21
study: engine
verdict: passed
short: 55% in self-play, not confirmed against Misty
---
# Does developing and castling early help?

**Question.** Marko's opening rule: develop fully and castle by move 7. Our engine almost never castled.

**Pass rule, written before running.** 95% interval of the score above 50% (E10c).

**Result.** 55.3% [51.6, 58.9] over 700 fresh games. Against Misty it added 8 points, range -2 to +17, which is not a pass.

**What changed because of it.** The rule is on by default. It also made our network out of date, which we found only later (017).

**Files.** `studies/engine/castle.py`, `castle2.py`, `results/castle2.log`
