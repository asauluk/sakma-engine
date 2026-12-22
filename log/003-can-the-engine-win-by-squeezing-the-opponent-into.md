---
title: Can the engine win by squeezing the opponent into zugzwang?
date: 2026-12-21
study: engine
verdict: failed
short: It squeezed more and finished less
---
# Can the engine win by squeezing the opponent into zugzwang?

**Question.** Marko's signature style: take away good moves until the enemy opens its own king, then strike.

**Pass rule, written before running.** The full sequence happens more often than for the balanced engine, and the score stays above 45% (E7).

**Result.** The enemy was short of safe moves 44% more often. The full sequence came up in 4% of games, against 8% for the balanced engine.

**What changed because of it.** We checked how rare true zugzwang is (010) and whether safe moves matter at all (004).

**Files.** `studies/engine/squeeze_final.py`, `results/squeeze_final.log`
