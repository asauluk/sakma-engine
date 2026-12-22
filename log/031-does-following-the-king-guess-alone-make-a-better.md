---
title: Does following the king guess alone make a better alarm?
date: 2026-12-22
study: stale-alarm
verdict: mixed
short: 93% on the failure it was built on, 85% in the repeat (032)
---
# Does following the king guess alone make a better alarm?

**Question.** The first alarm (030) mixed every square together and failed. Does it work if it follows only the guess about the king? And is it worth a move to look at that square on purpose?

**Pass rule, written before running.** The simple alarm: catch the known failure within 50 games in 80% of runs, at most 10% false alarms in 100 games. Looking on purpose: cut the wait by at least a quarter, at little cost in points.

**Guess beforehand.** 70% for the simple alarm, 20% for looking on purpose.

**Result.** The simple alarm passed: 93% of runs, 5% false alarms, a usual wait of 25 games, and no change to how the engine plays. Looking on purpose passed at one of three price levels, thinly. The wait fell to 17 games for about 0.7 points in 100 (range 2.0 lost to 0.7 gained).

**What it misses.** An opponent that stopped following the opening rule: caught in 4% of runs. The engine was too sure overall, but about right on the squares it could check.

**Limit.** The alarm was designed around the one failure it catches. The repeat is [032](032-does-the-king-guess-alarm-hold-up-on-new-games.md): the catch rate was 85%, and it did not carry over to new opponents.

**Files.** `studies/stale-alarm/look/RESULTS.md`
