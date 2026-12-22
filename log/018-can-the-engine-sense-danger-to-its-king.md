---
title: Can the engine sense danger to its king?
date: 2026-12-22
study: engine
verdict: passed
short: 54% in self-play, not proven against Misty
---
# Can the engine sense danger to its king?

**Question.** Knowing for free that the king is under attack was worth 15 points (013). How much of that can a fair guess get?

**Pass rule, written before running.** Better warnings than now, then 95% interval of the score above 50% at one and at three moves ahead (E22).

**Result.** 54.1% [51.2, 56.9] one move ahead, 53.5% [50.2, 57.0] three ahead. Misty: 47% with, 39% without, paired gain 7 points [-5, +19].

**The useful clue.** It came from Marko's "know what they would not do". The enemy did not take our king last turn, so any attack on it must be new.

**Error found, and the fix.** A trained danger network had learned its training moves by heart. A better trained one added almost nothing, so we dropped it.

**Files.** `studies/engine/dclass.py`, `dplay.py`, `results/dplay3.log`
