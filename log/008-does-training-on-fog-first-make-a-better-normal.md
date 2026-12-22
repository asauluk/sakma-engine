---
title: Does training on fog first make a better normal chess engine?
date: 2026-12-21
study: engine
verdict: failed
short: 48 to 50%, no gain
---
# Does training on fog first make a better normal chess engine?

**Question.** Same network, same total training. Half see foggy boards first, half see normal boards only.

**Pass rule, written before running.** Fog first scores above 50%, interval excluding it (E6).

**Guess beforehand.** 50% that it learns faster early, 10% that it ends stronger.

**Result.** 48 to 50% at every training size. Hiding pieces at random did the same.

**Limit.** A small test: players look one move ahead.

**Files.** `studies/engine/e6.py`, `e6.cpp`, `results/e6run.log`
