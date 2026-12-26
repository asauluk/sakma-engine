---
title: Does learning where hidden pieces are help?
date: 2026-12-21
study: engine
verdict: passed
short: 86% against the same engine guessing at random
---
# Does learning where hidden pieces are help?

**Question.** Two copies of the engine, same search. One places hidden pieces with a trained network, the other at random.

**Pass rule, written before running.** 95% interval of the score above 50%, 600 games (E1).

**Result.** 85.9% [83.2, 88.6]. An engine that sees the whole board still beats the trained one over 99% of the time.

**Files.** `studies/engine/PLAN.md`, `studies/engine/evaluate.py`, `results/eval.log`
