> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited. Rules, numbers and verdicts are unchanged.

# Risk management in fog of war chess: definitions and pass rules

Chess only. Everything below was written on 2026-12-22 before any run in this folder, except a 20-second speed check (120 self-play games, results not used).

## What we keep fixed
- Engine: private copy of engine/fog.cpp (E12 version), network net1, 32 guessed boards a move, search depth 1 plus captures, opening rule 40. Called "neutral": it plays the move with the best average.
- Values: every move on every guessed board gets u = tanh(centipawns / 600), from -1 (lost) to +1 (won). So "average" means average on a win-chance-like scale, not average pawns. This curve already flattens near won and lost. In pawn terms the neutral engine is therefore careful when ahead and bold when behind before we add anything.
- The true board is used only to study finished moves and to label. No player that competes reads it.
- Seeds: 300,000,000 to 399,999,999 are ours. match() uses seed + game/2, so batches are spaced by at least 100,000.
- Intervals: 95%, bootstrap over colour-swapped pairs, or over games for study data.

## Definitions
**Board guess (belief).** The network's probability for each enemy piece on each hidden square.

1. **Reconnaissance.** Uncertainty H = sum over hidden squares of the entropy of the guess, in bits. It is a stand-in for "number of possible boards", because our engine does not list boards. It ignores links between squares. Yield of a move = H just before it minus H just after it, before the enemy replies. Cost = average value given up against the best-average move, and development given up.
2. **Inference.** Calibration: when the engine says p, how often is it right. Reported as gap by confidence band, expected calibration error, and bits per hidden piece.
3. **Positional awareness.** Engine's value of its best move under fog, against the same search on the true board: correlation, average error, bias. Outside check: how well each predicts the final result.
4. **Risk.**
   - Average A(m) = mean of u over guessed boards. Floor W(m) = mean of the worst quarter. Ceiling B(m) = mean of the best quarter. Downside = A - W.
   - Risk appetite r from -1 to +1. Cautious (r > 0): play the best A + r(W - A). Bold (r < 0): play the best A + |r|(B - A). Neutral: r = 0.
   - What full sight is worth now (expected value of perfect information): mean over boards of the best move's u, minus the best A.
   - Lifting the fog, for the move played, using a separate reference set of 128 fresh guessed boards: 
     decision error = best reference average - reference average of the move played (known to be worse at the time);
     surprise = u on the true board - reference average of the move played.
   - Pure luck averages to zero. If surprise has a steady sign, that part is not luck but a repeated error in the guess or the search. This is the test that separates the two.

## Runs and pass rules
**R0 Record.** 1,200 neutral self-play games for study, split in half by game number: first half to look, second half to confirm. 400 more games sealed unread (seeds 390,000,000 and up), opened once at the end.
**R1 The four measures.** Descriptive, with intervals. One test: is mean surprise zero? "Not just luck" if its interval excludes 0 in both halves.
**R2 How much caution wins most?** r = -0.5, -0.25, +0.25, +0.5, +1 against neutral, 2,000 games each. The best goes to 4,000 fresh games. Pass: interval above 0.50 there. If none scores above 0.50 in the first round, neutral stands.
**R3 Ahead or behind?** (a) Curve steepness: 300 and 1,200 instead of 600, 2,000 games each. A steeper curve is more careful ahead and bolder behind. (b) The "standing" part of R4.
**R4 Appetite by condition.** Conditions, all from what the player itself can know, fixed now:
 standing (value of its best move: behind below -0.15, level, ahead above +0.15); stage (ply under 20, 20 to 49, 50 and later); hidden (3 or fewer unseen enemy pieces, 4 to 9, 10 or more); own king (exposure score 0 to 2 or 3 and more: steps off the back rank, missing own men next to it, and nearby squares attacked by enemy pieces we can see); enemy queen (alive or not).
 One batch per condition. In each game every level of the condition gets its own r, drawn at random from -0.5, 0, +0.5. So each batch tests all its levels at once. 6,000 games a batch.
 A level counts as a lead if r = +0.5 or -0.5 beats r = 0 by an interval above 0. With 13 levels and two comparisons each, about one false lead is expected at this threshold, so leads are only leads.
 Then the switching engine is built from the leads and plays (i) neutral and (ii) the best single r, 4,000 fresh games each. Pass: interval above 0.50 against both.
**R5 When is a scouting move worth it?** Scout reward = uncertainty (bits) on squares a move newly looks at, times a weight. Always on (two weights); only when full sight is worth more than its median; only when the favourite move has a large downside (above its 75th percentile), that is, before committing. 2,000 games each, best to 4,000 fresh games. Pass: interval above 0.50.
**R6 Lifting the fog.** Big moments = own turns after which the true value moved by 0.3 or more by our next turn. Good guess = the network's bits per hidden enemy piece better than the median for that stage and number hidden. Sort into good or bad guess against good or bad result. Break calibration down by piece, area, stage and stated confidence. A blind spot is a cell found in the first half with at least 200 cases that shows the same sign in the second half with an interval excluding 0.
**R7 Misty.** The winner and neutral on the same fresh seeds against Misty (commit 57214e5, v1.6). We usually score about 15%, so the sample can only show a large difference. Pass needs the paired interval above 0. Otherwise report direction and range only.
**R8 Sealed games.** Repeat R1's surprise test and R6's confirmed blind spots once on the 400 sealed games.

## Guesses beforehand (Claude's)
- Mild caution (+0.25) beats neutral: 45%. Neutral is already the right aim if the guesses and values are right. Caution can only win by correcting errors in them.
- Full caution (+1) loses: 85%. Bold loses: 80%.
- A steeper curve beats 600: 40%.
- Switching beats the best single setting: 25%.
- Some scouting rule passes: 45%.
- Mean surprise is negative (we are too hopeful): 75%.

# Added after reading R0 and R1, before any match result (2026-12-22)
R0 showed one large blind spot. In the middlegame the network expects the enemy king in the centre four times too often: when it is 45 to 95% sure of a king square it is right about 20% of the time. Likely cause: it was trained on games from before the opening rule, when our engine almost never castled. The players changed and the guess did not. This was found on study games between copies of our own engine.
**R9 Repair the guess.** Fine-tune the network on fresh games of the neutral engine (seeds 330,000,000 up), same training script. Pass: (a) fewer bits per hidden piece on fresh recorded games, interval excluding 0; (b) scores above 0.50 against neutral over 4,000 fresh games, interval above 0.50.
**R10 Is caution a stand-in for a good guess?** Best caution setting against neutral, both with the old network, then both with the repaired one, 4,000 games each, same seeds. If caution mainly covers for wrong guesses, its gain should shrink with the repaired network. Test: difference in gain, interval above 0. Claude's guess: 55% that it shrinks, 25% that we can show it.
Scouting thresholds for R5, from the first half of R0: full sight worth more than 0.0264; favourite's downside above 0.0998. Weights 0.01 and 0.03 per bit.

# Order changed (2026-12-22, after R2 round one and network training, before any R4 or R5 result was read)
R4 had just started with the old network and was stopped unread. R9 and R10 go first. If the repaired network passes R9, it becomes the base for R4, R5 and the final engines, since that is the engine we would really use. "Neutral" then means neutral with the repaired network. The best single setting is chosen again by R10.
R2 confirmation and R10 share runs: caution +0.5 against neutral, 4,000 fresh games with the old network (this is R2's confirmation), and the same seeds with the repaired one.

# Results so far (2026-12-22)
R1: mean surprise -0.026 and -0.027, intervals exclude 0 in both halves: not just luck. R2: half caution 0.530 [0.511 0.549] in round one, 0.493 [0.480 0.506] on 4,000 fresh games: NOT passed, neutral stands. R3a: curve 300 scored 0.435, 1,200 scored 0.488: 600 stays. R9: passed, both parts (1.54 to 1.24 bits; 0.564 [0.550 0.577]). R10: caution's gain with the repaired minus the old network +0.003 [-0.016 +0.021]: nothing shown. Base for R4 and R5: repaired network.
**R11 (written before running).** Record 600 games with the repaired engine (seeds 302,000,000 up). If the steady part of surprise comes from wrong guesses about pieces, mean surprise should move toward 0. Test: difference from R0, interval by game, excluding 0. Claude's guess: 70%.

# After R4 (2026-12-22)
R4: no level reached the bar for a lead (30,000 games, repaired network). So by the rule no switching engine is built from R4. Boldness hurt in 10 of 13 levels and helped in none. One near miss, on the edge: caution only when behind, +0.024 [-0.000 +0.050]. It runs against the common advice to gamble when behind.
**R4b, one follow-up, written before running, then we stop whatever it shows.** Caution +0.5 only when behind, neutral otherwise, against neutral, 8,000 fresh games (seeds 370,000,000 up). Pass: interval above 0.50. This is also the simplest possible switching engine. Claude's guess: 30%.

# Later results (2026-12-22)
R5: scouting rewards against neutral, 2,000 games each. Always on: 0.486 (weight 0.01), 0.384 (0.03). When full sight is worth a lot: 0.505, 0.424. Before a risky favourite: 0.506, 0.471. The best (0.506) goes to 4,000 fresh games as the rule says.
R11: passed. Mean surprise -0.0267 with the old network, -0.0239 with the repaired one, change +0.0028 [+0.0006 +0.0049]. So wrong piece guesses explain about a tenth of the steady error. The rest has another source, probably how boards are sampled (each square nearly on its own) or the shallow search. Not tested.
Sealed games opened once on 2026-12-22 for R8 (r8.log). They are used up.
R4b: 0.502 [0.494 0.510] over 8,000 fresh games: NOT passed. R5 confirmation: scouting before a risky favourite 0.497 [0.485 0.510] over 4,000: NOT passed.
R7: Misty at 1 second a move, 120 games, 7 crashed. On 53 shared seeds old network 0.113 [0.047 0.189], repaired 0.075 [0.019 0.151], difference -0.038 [-0.142 +0.057]: NOT passed, and too few games to say more.

# R12 Correct the values where the engine is too hopeful (written 2026-12-22, before any run)
Question: adding caution failed. Does learning how far each kind of move falls short of its promise, and subtracting that, win games?
Base: neutral with the repaired network, depth 1, 32 boards. The correction is a separate setting, off by default.
Data: new self-play games of the base (seeds 303,000,000 up), every legal move of sampled turns: what the engine knew about the move, its promised average, and its value on the true board. The true board is a training label only.
Fit: ridge regression of (true value - promised average) on facts known before the move, compared within the same turn, because only differences between moves of one turn change the choice. Turns weigh equally; only moves within 0.3 of the best promise count.
 C1 captures: which piece is taken and the value of the piece that takes, nothing else.
 C2 full: C1 plus floor, ceiling and average, moving piece, advance, new squares seen, stage and number hidden for captures. The weight learned on the floor is also a direct estimate of the best risk appetite.
Check on 300 other games (seeds 304,000,000 up): the true value of the corrected pick minus that of the plain pick. Offline pass: interval above 0. An arm that fails offline is still played once, since offline is not the goal.
Games: C1 and C2 against base, 2,000 each (seeds 372,000,000 up). The better one, if above 0.50, plays 4,000 fresh games (374,000,000 up). Pass: interval above 0.50. Then 60 paired seeds against Misty, for direction only, whatever happens.
Claude's guesses: C1 passes 25%, C2 passes 45%.
Results of R12: offline, true value gained per turn C1 +0.0007 [-0.0000 +0.0015], C2 +0.0009 [-0.0005 +0.0023], neither passed. Games: C1 0.481 [0.462 0.499], C2 0.484 [0.465 0.502]. NOT passed, no 4,000-game follow-up. Misty, direction only: {'neutral+': 55, 'corrfull': 58} paired 53 repaired 0.066 corrected 0.132 difference +0.066 [-0.028 +0.160]

# R13 Does "neutral is best" hold three moves ahead? (written 2026-12-22, before any run)
Engine tested: engine/fog.cpp as of 2026-12-22 11:08 UTC (md5 e05b6c43ab3e49f5c5e7da878fbff4dc), network net2, three moves ahead on the best 8 moves (depth 3, keep 8), danger sense on (danger 2, 200 boards), opening rule 40. Guessed boards 16 a move (the engine study's own tests used 12; 16 makes the worst quarter 4 boards). First 2 half-moves of each game random, as in its tests.
Setting: floor and ceiling are taken from the three-move values of the 8 kept moves, applied before the danger sense. The first cut to 8 moves stays on the average.
Arms against the same engine at r = 0, 800 games each, same seeds (376,000,000 up): half bold, half cautious, fully cautious, half bold only when behind, half cautious only when behind.
The best arm, if above 0.50, plays 2,000 fresh games (378,000,000 up). Pass: interval above 0.50. The finding "holds" if nothing passes. 800 games can show about 3.5 points, 2,000 about 2.2, so a smaller gain could be missed.
Yardstick for information, already measured at this depth by the engine study: net2 against net1 56.6% [52.9 60.2], danger sense 53.5% [50.2 57.0], 600 games each.
Note: the danger sense itself charges more than the plain odds for a risk to our king, so this base already has one targeted form of caution.
Claude's guesses: some arm passes 20%. Full caution loses 75%. Bold loses 80%.

R13 round one (800 games each): half cautious 0.527 [0.494 0.559], half bold 0.459, full caution 0.427, bold when behind 0.467, cautious when behind 0.489. Half caution goes to 2,000 fresh games.

# R14 The blind spot is itself information: unseen strikes on the queen (Marko's idea, written 2026-12-22 before any run)
Marko: a repeated weakness is information and can be accounted for. In lost games the costliest turn was not foreseen 42% of the time, and the queen was lost 41% of the time.
Danger = after our move, on the true board, an enemy piece can take our queen at a profit (queen undefended, or the attacker worth at least 200 less). Used as a study label only.
What the engine says now = share of 200 guessed boards on which that is so (calibrated).
Learned estimate = logistic model on what the player can know: that share, split into boards where the queen was already open to capture before our move (unlikely in truth, since the enemy just declined it) and boards where our move opens it; the network's odds of a hidden attacker on each line into the fog; number of such lines and hidden knight squares; queen defended or moved; how far forward it stands; unseen queen, rooks, minor pieces; stage; whether we just lost a piece to something.
Training 2,000 games of the engine (md5 as R13, one move ahead for speed; seeds 305,000,000 up), its six best moves of sampled turns. Moves with a visible enemy already able to take the queen are left out, since that is no blind spot.
**R14a First check** (1,000 fresh games, 306,000,000 up): does the danger differ between moves of the same turn? For pairs of moves of one turn where one opens the queen and the other does not, how often does each estimate rank them right. Pass: the learned estimate beats the calibrated share, interval by game above 0, and it saves bits. Also: among moves the engine rated under 5%, how often the strike is real by fifth of the learned estimate.
**R14b Games.** For the six best moves: value lowered by w x (learned danger - share on the boards already searched) x (value now - value a queen down). Three moves ahead, danger sense for the king on in both. w = 1 and 2 on 400 development games each (383,000,000), then the better on 2,000 fresh games (384,000,000 up). Pass: interval above 0.50.
Then Misty only if passed: 60 paired seeds, direction only unless the interval is above 0.
Claude's guesses: R14a passes 80%, R14b 35%.
**R14a result** (1,000 fresh games, 136,357 moves, 1,930 dangers). The danger does differ between moves of a turn: the plain share of 200 guessed boards ranks a pair right 95.3% of the time. The learned estimate 95.6%, gain +0.3 points [-0.04 +0.69]: just misses. It saves 0.0007 bits [0.0002 0.0012]. So R14a did NOT pass as written. Of all queen dangers, 84% are rated 5% or more by 200 boards, so at least for the queen the danger is mostly in the engine's picture. With only 16 boards a 5% danger shows on none of them 44% of the time.
**Change before R14b, no game played yet:** a third development arm, "share only": the same correction using the calibrated share of 200 boards and nothing learned about situations. It tells whether a gain comes from seeing more boards or from Marko's learned situations. 400 games as the others.
**R13 result:** half caution 0.500 [0.481 0.522] on 2,000 fresh games. Nothing passed, so the finding holds three moves ahead, for effects above about 2 points.
**R14b development** (400 games each): learned w=1 0.520 [0.474 0.566], learned w=2 0.520 [0.472 0.568], share only 0.537 [0.495 0.584]. By the rule the best, share only, plays the 2,000 fresh games.
**R14b result:** share only 0.514 [0.494 0.534] on 2,000 fresh games: NOT passed. No Misty games, as the rule says. The learned versions did not get fresh games.

# R15 Danger to all our pieces at once, against simply more boards (written 2026-12-22 before any run)
Base: the same engine as R13 and R14 (md5 e05b6c43, net2, three moves ahead on 8 moves, 16 boards, king danger sense), so results compare.
**Check.** For the six best moves, on 200 guessed boards and without search: the most the enemy could win by taking one of our knights, bishops, rooks or queen (its value, less the attacker's if we guard it). That is turned into lost value on the win-chance scale. The move's value is lowered by (average loss on the 200 boards - average loss on the 16 boards already searched). Weight fixed at 1, nothing fitted and nothing tuned, so no development games. In statistics this is a control variate: a cheap measure on many samples corrects a costly one on few.
**More boards.** The same engine without the check, with as many fully searched boards as fit in the check's time per move (measured on one thread, same games).
**R15a Offline,** 200 fresh games, sampled turns: value lost by each version's pick, judged by the same engine with 512 boards. Reported, not a gate.
**R15b Games,** 2,000 fresh games each, pairs of same seeds: (i) check against base (386,000,000 up), (ii) more boards against base (same seeds), (iii) check against more boards (387,000,000 up). 
Pass for the check: (i) interval above 0.50. Pass for "the gain comes from the danger check and not from more guessing": also (iii) above 0.50. If (i) passes and (iii) does not, the claim is only that more information helps. No Misty games unless (i) passes.
Claude's guesses: (i) 40%, (ii) 35%, (iii) 25%.
Timing (one thread, two rounds, 8 games each): base 45.6 and 50.4 ms a move, check 52.6 and 54.8, so the check costs 12% more. More boards therefore gets 18 boards. The offline test also shows 32 and 64 boards, about two and four times the time, for scale only.
R15a change after a 4-game trial of the script (69 turns, seen, not used): the judge uses 256 boards, not 512, for speed, and turns are sampled at 6%. The judge searches only its own best 8 moves, so a pick outside them counts as its worst searched move.
**R15 result.** (a) Value lost per move, judged by 256 boards, 1,025 turns: base 0.0211, check 0.0086, 18 boards 0.0155, 32 boards 0.0116, 64 boards 0.0104. Check against base -0.0126 [-0.0216 -0.0050]. (b) Games, 2,000 each: check v base 0.523 [0.503 0.543], more boards v base 0.521 [0.501 0.541], check v more boards 0.520 [0.501 0.539]. The check PASSED both rules, each by a thin margin.
