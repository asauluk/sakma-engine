---
title: How does it do against Stockfish?
date: 2026-12-22
study: engine
verdict: mixed
short: It works. Stockfish still wins
---
# How does it do against Stockfish?

**Question.** Marko asked for a plain check against the standard engine, and for any kind of position where ours has the upper hand.

**Pass rule, written before running.** Set beforehand for "works", "decent at normal chess" and "strong at fog" (E24, E25).

**Result.** No crashes and no illegal moves. In normal chess, five moves ahead, it breaks even near 1750 on Stockfish 16's own limited-strength scale, which is not a Chess.com rating. It lost all 40 games to full strength. In fog, Stockfish choosing moves on boards guessed by our network beat us: we scored 36.5% [30.2, 43.0]. No kind of position was a strength that held up.

**Error found, and the fix.** The referee called draws when a repetition was only possible next move. 88 games were played on.

**What changed because of it.** Our guessing is usable. Choosing the move is the weaker part.

**Files.** `studies/engine/sf.py`, `judge.py`, `edge.py`, `edge2.py`
