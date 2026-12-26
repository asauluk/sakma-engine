---
title: Does looking further ahead help in fog?
date: 2026-12-22
study: engine
verdict: passed
short: Three moves ahead beats one, 60%
---
# Does looking further ahead help in fog?

**Question.** An early check on 120 games had said no. Was that right?

**Pass rule, written before running.** 95% interval of the score above 50%, 600 fresh games (E16).

**Result.** Two moves ahead 56.2% [52.4, 59.6], three 59.8% [56.0, 63.3]. Against Misty 38% instead of 23%, paired gain 13 points [-1, +28], just short of a pass.

**Error found, and the fix.** The early check was too small. An earlier test with 20 times more thinking time had also put all of it into more guesses and none into depth.

**What changed because of it.** Three moves ahead is the default.

**Files.** `studies/engine/depth.py`, `results/depth.log`
