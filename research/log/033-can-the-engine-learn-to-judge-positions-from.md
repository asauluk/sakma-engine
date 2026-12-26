---
title: Can the engine learn to judge positions from Stockfish?
date: 2026-12-22
study: engine
verdict: passed
short: 56% three moves ahead, now part of the engine
---
# Can the engine learn to judge positions from Stockfish?

**Question.** Against Stockfish (028) our guesses were good enough and our choice of moves was the weak part. Can a small network learn what our own evaluation gets wrong?

**Pass rule, written before running.** At least 20% less error on held-back games, then 97.5% interval of the score above 50% in fog (E26).

**Result.** The network learned from about 1 million positions scored by Stockfish. Error fell by 44%. Three moves ahead it scored 55.9% [51.6, 60.3] over 600 fresh games. One move ahead it did not pass, 51.1% [48.0, 54.4]. Against Stockfish playing on our guesses, the score rose from 37.5% to 49.3%, a gain of 11.8 points [3.5, 20.0].

**What changed because of it.** It is part of the engine and the playable page. It made no clear difference in normal chess.

**Files.** `studies/engine/PLAN.md` (E26), `judge_ab.py`, `results/judge_ab.log`
