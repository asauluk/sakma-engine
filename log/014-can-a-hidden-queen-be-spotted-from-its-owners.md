---
title: Can a hidden queen be spotted from its owner's moves?
date: 2026-12-22
study: engine
verdict: passed
short: Right 51% of the time, against 24% from position
---
# Can a hidden queen be spotted from its owner's moves?

**Question.** Secret queen, a variant where one pawn is secretly a queen and everything else is visible.

**Pass rule, written before running.** Reading the moves lowers the guessing error on unseen games, and a player using it wins more (E19).

**Result.** The top guess was right 51% of the time, against 24% from position and 15% by chance. The player that watches scored 62.7% [60.2, 65.3].

**Error found, and the fix.** At first both sides revealed the queen at once, because the engine assumed the enemy already knew. We added a price for revealing it.

**Limit.** The opponent is our own engine. A person will be harder to read.

**Files.** `studies/engine/sq.py`, `sq_fit.py`, `sq_play.py`
