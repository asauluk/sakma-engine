> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited. Rules, numbers and verdicts are unchanged.

# Looking at the favourite king square on purpose: plan, written before any main game

2026-12-22. Follows ../RESULTS.md (the first alarm caught the past failure within 50 games in 12% of runs; bar was 80%).
Question: how much checking buys how early a warning, and what does it cost in points?

## The engine
Same engine as before (16 guessed boards, one move ahead, move 7 rule). Addition, off by default: if the enemy king is hidden,
the network puts 45 to 95% on one square, and that square has not been seen for 4 own turns, then among moves whose
score is within the PRICE LIMIT of the best, play the one most likely to bring that square into view (blockers drawn from
the network's own guess), if that chance is at least 30% and higher than for the engine's own move.
Levels: passive (never looks), 0.05, 0.15, 0.40 (score units, -1 to 1).

## The new alarm (king guess alone)
Each time the favourite square (stated odds 45% or more) comes into view by our own move: stated odds minus 1 if the king is there, else 0.
Minus the usual mean per check, summed per game. Same running total and threshold recipe as before: a false alarm in 5% of
100-game calibration runs. Every level gets its own calibration. The alarm uses only what the engine can see.

## Games, all fresh (seeds 420,000,000 to 439,999,999)
Per level. Old network: 1,000 calibration, 1,000 known opponent, 600 past failure (enemy that castles by move 7).
Current network: 1,000 calibration, known opponent (1,000 passive, 3,000 looking), 600 enemy without the move 7 rule.
Price = score of the looking engine (current network) against the same engine that never looks, calibration and known games pooled (4,000 a level).

## Pass rules
- Q0 passive king-only alarm: past failure caught within 50 games in at least 80% of runs, and false alarms at most 10% per 100 fresh games (both networks).
- Q1 the same, for at least one looking level.
- Q2 a level passing Q1 costs little: lower end of its 98.3% interval (three levels) above 47%.
- Q3 generalises: at a level passing Q1, current network against no move 7 rule caught within 50 games in at least 50% of runs.
- Q4 LOOKING ITSELF HELPS (the question that decides): at some level the average wait for a warning (capped at 100) on the past failure is at least
  a quarter shorter than passive, and the 98.3% interval of the difference (games resampled, thresholds held) excludes zero.
- The idea passes only if Q1, Q2 and Q4 hold at one and the same level.
If Q0 passes and Q4 fails, the conclusion is: follow the king guess, do not spend moves on looking.

## Claude's odds, before any game
Q0 70%. Q1 75%. Q2 75%. Q3 25%. Q4 35%. The idea as a whole 20%.
Reasoning: a rough sum from the first study (about half a check a game, guess wrong by about half each time) suggests the passive alarm
needs 10 to 25 games. Looking adds at most about 1.6 times as many checks, so its extra gain may be small.

## Seen before this plan
Development trials on seeds 418,500,000 to 418,520,029 (trial.py): frequencies of looks and checks and value given up only.
They changed the design twice: looks first assumed empty hidden squares and saw the target only 25% of the time;
they now use guessed blockers (about 60%). The first study's results are also known. No score or alarm of this design was looked at.
