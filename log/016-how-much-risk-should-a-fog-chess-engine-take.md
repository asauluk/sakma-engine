---
title: How much risk should a fog chess engine take?
date: 2026-12-22
study: risk
verdict: failed
short: No setting beat playing the best average
---
# How much risk should a fog chess engine take?

**Question.** Should it play for the average over its guesses, the worst case or the best case? Does that depend on the situation?

**Pass rule, written before running.** The best setting scores above 50% on 4,000 fresh games.

**Guess beforehand.** 45% that mild caution wins.

**Result.** Half caution scored 53.0% in round one and 49.3% [48.0, 50.6] on fresh games. Full caution 43%, boldness 38 to 46%. By situation, over 30,000 games, boldness helped nowhere, not even when behind. Careful only when behind: 50.2% [49.4, 51.0] over 8,000.

**Error found, and the fix.** The round one winner was luck. Fresh games caught it.

**What changed because of it.** The engine keeps playing the best average. Agrees with Parker, Nau and Subrahmanian, who found averaging beats worst-case play in Kriegspiel.

**Files.** `studies/risk/RESULTS.md`, `studies/risk/PLAN.md`
