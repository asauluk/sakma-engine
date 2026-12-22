---
title: Can the engine learn where it is too hopeful?
date: 2026-12-22
study: risk
verdict: failed
short: 48%, no gain
---
# Can the engine learn where it is too hopeful?

**Question.** Learn which moves fall short of their promise, and subtract that.

**Pass rule, written before running.** 95% interval of the score above 50% on fresh games (R12).

**Guess beforehand.** 25% for captures, 45% for the full version.

**Result.** Captures only 48.1% [46.2, 49.9], full version 48.4% [46.5, 50.2]. The engine is too hopeful about nearly all its good moves at once, so correcting it rarely changes which is best.

**Files.** `studies/risk/correction/`
