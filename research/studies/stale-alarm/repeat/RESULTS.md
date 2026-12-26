# Repeat of the king guess alarm: results

2026-12-22. Alarm frozen from ../look/, plan and odds written first, 18,000 new games, scored once.

## Answer
The result repeated, but the free alarm works only on the failure it was built on. It missed both kinds of outdated guess it had never met.
Looking on purpose held up better than last time, and it helped with one of the two new kinds, though not enough to count as caught.

Share of runs with a warning within 50 games (within 100 in brackets):
| Enemy | All fairly sure turns: said, right | Checked turns: said, right (never looks) | Never looks | Looks (0.15) | Alarm on game results alone |
|---|---|---|---|---|---|
| Castles by move 7, old network (the past failure) | 83%, 46% | 74%, 35% | 85% (99.5%) | 99.8% (100%) | 11% (29%) |
| Castles long, new | 76%, 55% | 69%, 48% | 7% (19%) | 31% (66%) | 4% (12%) |
| Walking king, new | 77%, 59% | 70%, 62% | 2% (5%) | 2% (7%) | 0% (1%) |
| Drops the move 7 rule | 77%, 64% | 76%, 72% | 0.5% (2%) | 1% (4%) | 6% (15%) |
| Known enemy, old network (false alarms) | 83%, 82% | 78%, 74% | 3% (8%) | 1% (3%) | 3% (8%) |
| Known enemy, current network (false alarms) | 75%, 73% | 71%, 64% | 2% (4%) | 4% (9%) | 2% (5%) |

## Against the written rules
| Rule | Odds | Result |
|---|---|---|
| R1 free alarm repeats on the past failure | 75% | pass: 85% (bar 80%, range 72 to 93%), false alarms 8.1% (bar 10%) |
| R2 catches both kinds it never met | 40% | FAIL: 7% and 2% (bar 50%) |
| R3 catches the enemy without the move 7 rule | 5% | FAIL: 0.5% |
| R4 looking is worth it | 30% | pass on all four parts |

R4 in detail: median wait 17 games against 29. Average wait 46% shorter (9.6 to 22.5 games). With the alarm's settings reset from this round's games and
allowed to vary, 10.7 to 29.1 games shorter, so last round's main doubt is answered. False alarms 8.7%. Price 0.6 points in 100 (1.7 lost to 0.6 gained).
R4 was judged on the past failure only.

## What it means
- The alarm compares the guess only with squares that come into view. Against the walking king the engine is badly wrong overall (said 77%, right 59%),
  yet on the squares it checked it did about as well as against the known enemy (62% against 64% right). Nothing looks unusual, so no alarm follows.
- Against the long castler the checks do show the error, but come too rarely (0.31 a game). Looking doubles them, and the share caught within 100 games goes from 19% to 66%.
- So the limit is what can be seen, more than how the numbers are added up. This held for three of the four outdated guesses we tried.
- The new enemies are built by us. No enemy from outside has been tried.

## Consequence
Say "repeated on the failure it was built on, did not carry over to new ones". Do not say it detects outdated guesses in general.
Looking stays switched off by default. It is worth having where an early warning matters more than about half a point.
Idea not tested: also use the turns when the enemy king comes into view anywhere, not only on the favourite square.

The game files are not included; the seeds rebuild them. File paths were edited for publication, so FROZEN.sha256 matches the original files and not these copies.
