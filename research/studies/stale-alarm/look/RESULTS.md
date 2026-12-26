# Looking at the favourite king square on purpose: results

2026-12-22. Plan, odds and code were frozen before the first main game (PLAN.md, FROZEN.sha256). 26,800 fresh games, scored once.

## Answer
The idea passed its written rule at one of three levels (price limit 0.15), by a thin margin. Most of the improvement did not come from looking.
It came from following the king guess alone, which costs no moves: the past failure is caught within 50 games in 93% of runs,
against 12% for the first alarm. Looking on purpose then cuts the usual wait from 25 games to 17.

| Level | Checks a game | Usual wait for a warning (median) | Caught within 50 games | Worst false alarms per 100 games | Points given up |
|---|---|---|---|---|---|
| Never looks | 0.52 | 25 games | 93% | 5% | 0 |
| 0.05 | 0.76 | 20 | 98% | 12% (over the 10% bar) | none seen (+0.8, range -0.1 to +1.8) |
| 0.15 | 0.90 | 17 | 99.7% | 8% | 0.7 (range 2.0 lost to 0.7 gained) |
| 0.40 | 1.24 | 14 | 100% | 20% (over the bar) | 6.9 (range 5.3 to 8.4) |

Checks, wait and catch rate: old network against an enemy that castles by move 7 (600 games a level).
Points: current network against the same engine that never looks (4,000 games a level, 98.3% ranges).

Rule of thumb from these games: a warning takes about 13 to 17 checks however they are obtained. Looking buys checks faster; it does not make a check worth more.

## Against the written rules
| Rule | Odds | Result |
|---|---|---|
| Q0 never looks, king guess alone: 80% within 50 games, false alarms at most 10% | 70% | pass (93%, 5%) |
| Q1 same for a looking level | 75% | pass at 0.15 only |
| Q2 that level costs little | 75% | pass (lower end 48.0%, bar 47%) |
| Q3 also catches the enemy without the move 7 rule, 50% within 50 games | 25% | FAIL (4%) |
| Q4 looking shortens the wait by a quarter or more | 35% | pass at 0.15 (32% shorter, difference 0.9 to 17.7 games) and 0.40 |
| Whole idea, Q1, Q2 and Q4 at one level | 20% | pass at 0.15 |

## What weakens it
1. Q4 held the alarm's settings fixed, as the plan said. Extra check after the fact (extra.py): letting the 1,000 calibration games vary too,
   the wait at 0.15 is shorter in 98% of draws, but the 98.3% range is 26.7 games shorter to 2.4 longer. It is at least a quarter shorter in 68% of draws.
2. False alarm rates are uncertain by the same check (at 0.15: 2 to 23% for the old network), so passing at 0.15 and failing at 0.05 is partly luck.
3. One failure only, the one that inspired the design. The second kind of change (Q3) is missed.
4. The cost was measured with the current network, the early warning with the old one.

## Why the second change is missed (after the fact)
Against the enemy without the move 7 rule the engine is overconfident across all its fairly sure turns (says 77%, right 65%),
but on the few turns where it could check, it said 74% and was right 72%. The squares that can be checked are not the ones where it is wrong.
Deliberate looks shift this somewhat (said 68%, right 54%, 221 looks), too few to raise an alarm in time.

## Next
A repeat of 0.15 against never looking, on new seeds, with several thousand calibration games and at least two other kinds of outdated guess. Then decide whether looking belongs in the engine.
Until then: use the free alarm on the king guess, and do not switch looking on.

The game files (8 MB) are not included; the seeds rebuild them. File paths were edited for publication, so FROZEN.sha256 matches the original files and not these copies.
