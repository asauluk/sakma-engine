---
title: The network's picture of the opponent was out of date
date: 2026-12-22
study: risk
verdict: passed
short: Fixing the guess: 56%, more than any risk setting
---
# The network's picture of the opponent was out of date

**Question.** The risk study recorded games to separate bad luck from repeated error. One blind spot stood out.

**Pass rule, written before running.** Fewer bits per hidden piece, and above 50% on 4,000 fresh games.

**Error found, and the fix.** The network had learned from games before the opening rule (005), when our engine rarely castled. When it was 45 to 95% sure of the king's square, it was right 21% of the time. Nothing in its own confidence warned us. We retrained it on current games.

**Result.** Right 62% of the time in the same band. 56.4% [55.0, 57.7] over 4,000 fresh games, and 56.6% three moves ahead. Against Misty it showed no gain.

**What changed because of it.** It became the default network (`net2`). Rule since then: when the engine's play changes, retrain its picture of the opponent.

**Files.** `studies/risk/guess.py`, `gen2.py`, `studies/engine/net2.py`
