---
title: Does the king guess alarm hold up on new games?
date: 2026-12-22
study: stale-alarm
verdict: mixed
short: Repeats on the failure it was built on, does not carry over to new ones
---
# Does the king guess alarm hold up on new games?

**Question.** The alarm from 031, frozen, on 18,000 new games. Does it still catch the failure it was built on, and does it catch opponents it has never met?

**Pass rule, written before running.** Catch the known failure within 50 games in 80% of runs, with at most 10% false alarms in 100 games. Catch both new opponents in 50% of runs.

**Guess beforehand.** 75% that it repeats, 40% that it carries over.

**Result.** It repeated: 85% of runs, false alarms 8.1%. It did not carry over: 7% for an opponent that always castles long and 2% for one that walks its king to the middle. The opponent that drops the opening rule was still missed, 0.5%.

**Looking on purpose.** This part held up. The usual wait fell from 29 games to 17, for about 0.6 points in 100 (range 1.7 lost to 0.6 gained). It was judged only on the known failure and stays switched off.

**Why it misses.** The alarm can only check squares that come into view. Those are often not the squares where the engine is wrong, or they come up too rarely.

**Limit.** We built the new opponents ourselves. None from outside has been tried.

**Files.** `studies/stale-alarm/repeat/RESULTS.md`
