---
title: Does studying Misty's games help against Misty?
date: 2026-12-21
study: engine
verdict: failed
short: +11 points at first, 0 on new games
---
# Does studying Misty's games help against Misty?

**Question.** Train the hidden-piece network on saved games against Misty, a stronger open-source engine.

**Pass rule, written before running.** Higher score on shared new seeds, interval above 0 (E9).

**Result.** First match +11 points [-2, +25]. New seeds 0 [-13, +12]. Pooled +8 [-2, +18].

**What changed because of it.** A promising first round now always gets fresh games before we believe it.

**Files.** `studies/engine/final_ab.py`, `results/final_ab.log`
