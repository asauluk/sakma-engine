---
title: How strong is each version?
date: 2026-12-22
study: engine
verdict: described
short: About level with a time-limited Misty in fog
---
# How strong is each version?

**Question.** What rating does each version get, measured the same way every time?

**How it is measured.** In fog, our own ladder, with the first version set at 1000. In normal chess, games against the Maia bots, whose Lichess ratings are known. The rules were written first.

**Result.** In fog the engine stands at 1175 (1140 to 1216), up from 1089 before it learned to judge positions. Misty stands at 1169 (1121 to 1228), held to 0.05 seconds a move of search and a smaller memory. Head to head with Misty it scored 51% over 120 games (43% to 60%), against 38% over 119 games before. In normal chess it is about 1600 on the Lichess blitz scale at three moves ahead, 1830 at five.

**Limit.** We have not played Misty at its normal settings, and expect it to be stronger there. No rated person has played the engine, so none of these is a human rating.

**Files.** `studies/engine/RATINGS.md`, `RATINGS_RULES.md`, `rate.py`, `games/ladder.jsonl`, `games/l_judge.jsonl`
