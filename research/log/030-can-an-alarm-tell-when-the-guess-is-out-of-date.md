---
title: Can an alarm tell when the guess is out of date?
date: 2026-12-22
study: stale-alarm
verdict: failed
short: Caught the known failure in 12% of runs, needed 80%
---
# Can an alarm tell when the guess is out of date?

**Question.** The network was confidently wrong once the opponent started castling (017). Can the engine notice that by itself, from the hidden squares that come into view?

**Pass rule, written before running.** Three tests, all needed: catch that failure within 50 games in 80% of runs, at most 10% false alarms in 100 games, and faster than watching results.

**Guess beforehand.** 45% that all three pass.

**Result.** It caught the failure within 50 games in 12% of runs. False alarms were 6 to 7%, and it beat watching results in 2 of 3 cases. So it passed two tests and failed the main one.

**What it confirmed.** On turns when the king was hidden and the old network was fairly sure of its square (45 to 95%), it averaged 74% confidence and was right 23% of the time (7,108 guesses). Counting every guess above 45%, including the nearly certain ones, which mostly come early in the game, it averaged 83% and was right 48% of the time. Its own doubt never rose.

**Why it missed.** Checked afterwards: the square it was wrong about came into view on only 3% of the turns when it was fairly sure. Shown every hidden square, the same alarm needed about 11 games.

**Prior work.** PITMonitor (2026) does this in general but needs the true answer each time. Details in [GAPS.md](../GAPS.md).

**Files.** `studies/stale-alarm/RESULTS.md`
