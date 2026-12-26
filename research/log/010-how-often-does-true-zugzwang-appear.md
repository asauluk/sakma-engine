---
title: How often does true zugzwang appear?
date: 2026-12-22
study: engine
verdict: described
short: Almost never in our games
---
# How often does true zugzwang appear?

**Question.** How often would the side to move rather skip its turn?

**Result.** Almost never, over 21,491 enemy turns. The measure catches 20 to 28% of puzzles labelled zugzwang by Lichess and wrongly flags 1% of ordinary ones, so it misses many but rarely cries wolf.

**What changed because of it.** We stopped steering for pure zugzwang and count safe moves instead.

**Files.** `studies/engine/zug_check.py`, `puzzles_build.py`
