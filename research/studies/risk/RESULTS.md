# Risk management in fog of war chess: results

Chess only. Rules and definitions were written before the runs: PLAN.md. Prior work: PRIOR_WORK.md. Intervals are 95%. "Neutral" is our engine playing the move with the best average over 32 guessed boards.

## Risk
| Test | Games | Score | Verdict |
|---|---|---|---|
| Half caution v neutral, round one | 2,000 | 0.530 [0.511 0.549] | lead only |
| Half caution v neutral, fresh games | 4,000 | 0.493 [0.480 0.506] | did not pass |
| Same, both with the repaired network | 4,000 | 0.496 [0.483 0.509] | nothing |
| Quarter caution | 2,000 | 0.513 [0.495 0.531] | not separable from 0.50 |
| Full caution (plays for the worst quarter) | 2,000 | 0.431 [0.412 0.451] | loses |
| Quarter bold, half bold | 2,000 each | 0.462, 0.378 | lose |
| Careful only when behind, fresh games | 8,000 | 0.502 [0.494 0.510] | nothing, and any effect is under about 1 point |
| Steeper value curve (300), flatter (1,200) | 2,000 each | 0.435, 0.488 | 600 stays |

**By condition (30,000 games, famsum.log).** Conditions: behind, level, ahead; early, middle, late; pieces hidden; own king safe or exposed; enemy queen alive or gone. Caution reached the bar in none of 13 levels. Boldness hurt in 10 and helped in none, including when behind (-2.9 points). So no switching engine was built beyond "careful only when behind", which gained nothing.

Reading: averages on a win-chance scale already handle risk about as well as we can. Mild caution costs nothing and brings more draws (27% against about 20%). This agrees with Parker, Nau and Subrahmanian, where averaging beat worst-case play in Kriegspiel, and adds the middle settings and the conditions, which we did not find published.

## The guess mattered more
- The network expected uncastled kings, because it learned from games before the castling rule. When 45 to 95% sure of the king's square it was right 21% of the time.
- Retrained: 1.54 to 1.24 bits per hidden piece, right 62% of the time in that band. Score 0.564 [0.550 0.577] over 4,000 fresh games.
- Lesson: change how the engine plays and its picture of the opponent goes out of date, without any warning in its own confidence.

- Against Misty (1 second a move, depth 1) the repair showed no gain: 7.5% against 11.3% on 53 shared seeds, difference -3.8 points [-14.2 +5.7]. The engine study saw the same at depth 3 (36% against 38%). So the gain is proven only against our own engine.

## Luck or error, with the fog lifted (old network, 1,200 games, 108,197 turns)
- Surprise = value on the true board minus the expected value. Pure luck would average 0. It averaged -0.027 in both halves and -0.028 on the 400 sealed games. So part of "bad luck" is the same mistake repeated.
- It is worst for captures (-0.06) and for moves with a large known downside (-0.13).
- The repaired network removed only about a tenth of it (change +0.0028 [+0.0006 +0.0049]). Source of the rest: not known.
- Promises are too rosy for another reason: the best-looking of many noisy estimates is overrated by 0.006 on average (the optimizer's curse).
- Big moments (5,172): good guess and good result 23%, good guess and bad result (unlucky) 20%, bad guess and good result (lucky) 25%, bad and bad 32%. A bad guess raised the chance of a big fall from 1.9% to 3.1% a turn.
- Costliest turn of 946 lost games: a gamble the engine knew about 43%, not foreseen 42%, sound even on the true board 10%, a move it knew was worse 5%. 91% were a strike by a piece it could not see. The queen was lost 41% of the time. The striker's square had been given a median chance of 5% (all big falls to unseen pieces).
- Blind spots: 56 cells (piece, zone, stage) found in the first half, 51 held in the second, 48 of those on the sealed games. The largest are the castled king and its rook, and they mostly went away with the repair.

## Reconnaissance
- An average move removes 0.3 bits of doubt. The top tenth of scouting moves remove 3.6. More than half of those are captures.
- Quiet scouting moves go worse than expected more often than other quiet moves (surprise -0.04 against -0.02).
- Paying extra for scouting: always 0.486 and 0.384 (small, large reward); only when full sight is worth a lot 0.505 and 0.424; only before a risky move 0.506 and 0.471. The best one on 4,000 fresh games: 0.497 [0.485 0.510], did not pass.
- Our measure adds up squares as if independent. It is not a count of possible boards.

## Positional awareness
- Under fog the engine's value and the same search on the true board correlate at 0.986, with an average gap of 0.048.
- Both predict the final result about equally (late game: 0.69 under fog, 0.70 without). Its weak point is not who is ahead but the sudden strike.

## Limits
- Main tests: one shallow engine (depth 1 plus captures) and one network family. Three moves ahead was checked with fewer games (see below).
- "Worst boards" are the engine's own guesses. If the real danger is not among them, caution cannot see it.
- Almost all games are against copies of itself.

## Correcting the values where the engine is too hopeful (R12)
General caution failed, so we tried learning the error itself. From 1,500 recorded games (39,241 turns, 1.1 million moves) we fitted how far each kind of move falls short of its promise, and subtracted it. Files: correction/. Off by default, so the current engine is unchanged.
- Captures only: 0.481 [0.462 0.499] over 2,000 fresh games. Full correction: 0.484 [0.465 0.502]. Neither passed.
- Why: only about 1% of the shortfall that differs between moves of the same turn could be predicted. Moves close to the best are too hopeful by 0.023 on average, against 0.030 for the move chosen. An error shared by all the moves does not change which one is best.
- The weight learned on a move's worst quarter was about -0.05, close to none. That is a second, separate sign that the best risk appetite for this engine is near neutral.
- Against Misty (direction only): {'neutral+': 55, 'corrfull': 58} paired 53 repaired 0.066 corrected 0.132 difference +0.066 [-0.028 +0.160]. Too few games to conclude anything.

## What did help
Better information. The retrained guess (56.4%), and in the engine study an estimate of danger to our own king (54.1% [51.2 56.9] over 1,000 fresh games, a different method and engine setting).

## Three moves ahead (R13)
Engine: today's engine/fog.cpp (md5 e05b6c43, 2026-12-22 11:08 UTC), net2, best 8 moves searched three moves deep, king danger sense on, 16 guessed boards. Files: depth3/.

| Setting v neutral | Games | Score |
|---|---|---|
| Half cautious, round one | 800 | 0.527 [0.494 0.559] |
| Half cautious, fresh games | 2,000 | 0.500 [0.481 0.522] |
| Fully cautious | 800 | 0.427 [0.395 0.457] |
| Half bold | 800 | 0.459 [0.426 0.492] |
| Half bold only when behind | 800 | 0.467 [0.440 0.492] |
| Half cautious only when behind | 800 | 0.489 [0.463 0.516] |

Nothing passed. The finding holds for the stronger engine, for effects above about 2 points. For comparison, better information at this depth (engine study, 600 games each): retrained guess 56.6% [52.9 60.2], king danger sense 53.5% [50.2 57.0]. That sense is itself a targeted form of caution, so "neutral" here means no caution beyond it.

## The blind spot as information: strikes on our queen (R14, Marko's idea)
Files: queen/. Danger = after our move the enemy could take our queen at a profit, checked on the true board for study only.
- **It differs between moves of the same turn,** unlike the too-hopeful error above. The share of 200 guessed boards ranks a dangerous and a safe move of one turn in the right order 95.3% of the time.
- **Learned situations added almost nothing:** 95.6%, gain +0.3 points [-0.04 +0.69], just short of the pass rule. Tested on 136,357 moves from 1,000 fresh games.
- **Most queen dangers are not outside the engine's picture.** 200 boards rate 84% of them at 5% or more. The playing engine looks at only 16 boards, and a 5% danger shows on none of those 44% of the time. So part of "not foreseen" is too few guesses, not a wrong picture. This was checked for the queen only.
- **Games, three moves ahead:** simply using the 200-board share scored 0.537 [0.495 0.584] in 400 development games, then 0.514 [0.494 0.534] on 2,000 fresh games. Not passed. A gain of up to about 3 points is still possible. The learned versions scored 0.520 in 400 games each and were not taken further.

## Danger to all our pieces at once (R15): passed
Files: allpieces/ (setting `wall`, off by default). Same engine as R13 and R14. For the six best moves, a quick look at 200 guessed boards asks how much the enemy could win by taking a knight, bishop, rook or queen. The move's value is then corrected by how far the 16 fully searched boards over- or understate that. Nothing is fitted or tuned. This is a known statistical method (control variates).

| Match, three moves ahead | Games | Score |
|---|---|---|
| Check v today's engine | 2,000 | 0.523 [0.503 0.543] |
| 18 boards, same thinking time as the check, v today's engine | 2,000 | 0.521 [0.501 0.541] |
| Check v 18 boards | 2,000 | 0.520 [0.501 0.539] |

- Both rules written beforehand passed: the check wins, and it wins more than the same time spent on more full guesses. The margins are thin: every interval nearly touches 0.50, and the first two matches share seeds and an opponent. One repeat on new seeds would settle it.
- Move choice, judged by the same engine with 256 boards on 1,025 turns: value lost per move 0.021 for today's engine, 0.009 with the check, 0.016 with 18 boards, 0.010 with 64 boards. So the check, at 12% more time, chose about as well as roughly four times the thinking time. This judge shares the engine's own picture of the board, so it measures less sampling noise, not a truer picture.
- Two more boards helping as much as 2 points is more than we expected and may be partly luck.
- Not tested against Misty or people.
- Reading: this is not caution. It moves a value up as often as the 16 boards overstate a danger. Again, better information helped where risk appetite did not.
