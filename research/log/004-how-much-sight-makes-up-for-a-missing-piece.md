---
title: How much sight makes up for a missing piece?
date: 2026-12-21
study: engine
verdict: passed
short: Safe moves predict the winner beyond material
---
# How much sight makes up for a missing piece?

**Question.** An extension of the Australian work on unequal sides (Smet and others 2003, Scholz and others 2005): one side starts without a piece but sees more.

**Pass rule, written before running.** The difference in safe moves improves the forecast beyond the handicaps and material, interval above 0 (E8).

**Result.** Searching one move deeper scored 82 to 88%, in line with their published 85 to 98%. Seeing about 5% of hidden squares made up for a missing knight, 9% for a rook, 17% for a queen. Safe moves added 0.029 bits a game [0.023, 0.035].

**Limit.** We had read only the 2003 abstract and a summary of the 2005 paper, so the set-ups may differ. Predicting the winner is not the same as causing the win.

**Files.** `studies/engine/asym.py`, `asym_fit.py`
