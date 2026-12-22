---
title: Can the enemy's moves reveal its hidden king in fog?
date: 2026-12-22
study: engine
verdict: failed
short: Real but useless, and worse against Misty
---
# Can the enemy's moves reveal its hidden king in fog?

**Question.** The method that found the secret queen (014), used on the king in fog.

**Pass rule, written before running.** Saves bits on the true square, interval above 0. Then games (E21).

**Result.** It saved 0.0025 bits [0.0018, 0.0031] out of about 2, so it passed on paper and was too small to play with. Against Misty it made the guess worse. Threats revealed no more than ordinary moves.

**Error found, and the fix.** A control run with every move visible made the guess worse, which should be impossible. The clue was pointing at the square a piece had just left. All earlier numbers were thrown out.

**Files.** `studies/engine/ev.py`, `ev_test.py`, `results/ev_test.log`
