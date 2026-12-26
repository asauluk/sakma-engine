> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited, and E5 was removed because it used private games. Rules, numbers and verdicts are unchanged.

# Fog of war chess, version 1: plan, written before any training result

Rules: OpenSpiel dark chess. You see only squares your pieces can move to. No check; taking the king wins. Small differences: repetition, 50-move and 300-ply games are draws.

How the engine thinks: (1) remember what it saw, (2) a small network, trained on self-play, says how likely each enemy piece is on each hidden square, (3) sample full boards from that guess, search a few moves on each, play the move that is best on average.

Players compared, identical search in all but the first two: random; greedy (takes the most valuable piece it sees); sight-only (treats hidden squares as empty); uniform (places hidden pieces at random); learned (the network); cheat (sees everything, the ceiling).

E1 Does learning the hidden position help? Learned vs uniform, 600 games, colours swapped. Pass: 95% interval of the score above 0.50.
E2 How much is hidden information worth? Learned vs cheat and uniform vs cheat.
E3 Marko's style: enemy mobility x3, king pressure x4, own material valued at 0.7. Same network and search, vs the normal style. "Costs little" if the interval's lower end is at least 0.45. Also check it really gives up material: share of wins in which it was 3 or more pawns down at some point.
E4 Habits: opponent A likes to advance on files e-h, opponent B on files a-d. Fine-tune the network on games against A only.
  Pass: specialist's score vs A beats the general network's by at least 0.03, interval above 0.
  The switch question: what does the specialist lose when the opponent switches to B?
Evaluation games use new seeds, never training games.

# E5 left out
It used one person's private game history, so neither the data nor the result is published.

# E6 Marko's question: does training on fog first make a stronger normal-chess engine? (written before any E6 run)
One network, two uses: it reads the board (enemy pieces it cannot see are blank, plus a "visible" plane) and predicts the game result. Player = the network's judgment of the position after each legal move, one move ahead, full board, normal chess (taking the king wins, as in our engine).
Arms, all with the same total number of training positions, fog included in the budget:
 N normal only; F first half fog views, then normal; R first half with the same share of enemy pieces hidden at random, then normal.
The positions are the same games in all arms; only what is hidden differs. Budgets: 20k, 80k, 320k, 1.28M positions, one pass each. Seeds: 6 per cell.
Strength: every F and R network plays the N network of the same seed and budget, colours swapped, random 4-ply openings.
Pass, per budget: F's score against N above 0.50 with the 95% interval (over seeds and game pairs) excluding 0.50, and F also above R if we want to credit fog itself.
Claude's guesses beforehand: 50% that fog-first learns faster at small budgets, 10% that it is stronger at the full budget.

# E7 Marko's order: squeeze into zugzwang, king opened by the enemy's own move, strike (rule written after tuning on development seeds, before the final seeds)
Chosen setting: 40 per safe move taken away, 30 per step of king exposure. Squeezed = enemy with 6+ men has 13 or fewer safe moves (lowest tenth or so). Sequence = squeezed, then within 5 turns the enemy's own move opens its king to 3+ attacked squares, then we take the king within 10 turns.
Final: 800 new games against balanced, next to balanced against itself on the same seeds. Pass: full sequence more often, interval above 0, and score lower end at least 0.45.

# E8 Building on the Australian asymmetry studies (rules written after a small speed pilot, before the main run)
Prior work we extend: Smet, Calbert, Scholz, Gossink, Kwok, Webb (2003), "The effects of material, tempo and search depth on win-loss ratios in chess"; Scholz, Hengst, Calbert et al. (2005), "Machine learning for adversarial agent microworlds" (MODSIM05). We read the 2003 abstract only (the paper is paywalled) and a machine-made summary of the 2005 paper, so their exact set-up may differ from ours.
Check (E8a), normal chess, both sides see everything: their abstract says searching one move deeper gives "an advantage of between 85%-98%". Ours: one ply deeper at depths 1, 2, 3. Reproduced if the scores fall in or touch that range. Also theirs: skill leverages small inequalities, so one extra pawn should be worth more at depth 3 than at depth 1.
Extension (E8b), fog: one side starts without a pawn, knight, rook or queen. How much extra sight (chance to see each hidden square) or tempo (chance of a second move in a row) brings it back to an even score?
New part (E8c), the squeeze: average safe moves of both sides over plies 16-23. Pass if adding the safe-move difference improves held-out prediction of the winner beyond the handicaps and the material balance at ply 23, with the 95% interval of the log-loss gain above 0.
Pilot seen before writing this: depth 2v1 0.86, 3v2 0.90, 4v3 0.81 (24 games); a missing knight 0.37; with 10% tempo 0.53; with 50% sight 0.87.

# E9 How we beat Misty, and can we do it more often? (written after reading 26 saved games, before the runs below)
What the saved games show: 3 wins and 2 draws in 26. In all three wins Misty lost a piece to something it could not see by about ply 32, and ours held the edge for 60 to 130 plies until Misty's king walked into a capture. No squeeze came first. Misty kept the real position among its possibilities in 23 of 26 games, so this is mostly not its known belief bug. Six of our 13 losses as Black were one trap: a queen goes to a4 unseen and takes the king on e8 once the d-pawn has moved.
E9a Thinking time: ours with 32, 128 and 512 guessed boards against itself, then 5,000 guesses (about 1 s a move) against Misty at the same setting as before.
E9b Learn this opponent: fine-tune the hidden-piece network on the saved Misty games, then play new seeds, half with the general network and half with the Misty-studied one, everything else equal. Pass: higher score, 95% interval of the difference above 0. Also report the share of games where our king falls by ply 35.

# E10 Where is the king? (written before running)
E10a Placement: in self-play positions from new seeds where the enemy king is hidden, the odds the network gives the true king square, by move number. Baseline: how often kings stand on each square at that move number, for that colour, in separate training games, limited to squares we cannot see. Pass: network better in bits, interval above 0 (by game).
E10b Marko's question, does the reply to a threat give the king away? For every enemy reply, compare the network's odds on the hidden king before and after it. Replies after we newly attack a visible enemy piece ("provocations") against replies after ordinary moves. To keep direct sight apart, only count turns where the king stayed hidden, and subtract what is learned merely from squares that changed visibility by also scoring a version in which the reply is ignored (memory frozen, only sight updated). Pass: provocations give more reply-information than ordinary moves, interval above 0. Claude's guesses beforehand: 70% that provoking helps against simple opponents, 30% against Misty.
E10c Marko's move-7 rule: how often our engine castles, by which move, and the score by when the king leaves the centre. Then the same engine with a reward for castling and developing by move 7. Pass: scores above 0.50 against the engine without the reward, interval above 0.50.
Claude's guess for the later "leave one false way out" test: 60% that it beats taking away every safe move.

# E9c Final Misty comparison (written after 79 paired seeds gave the Misty-studied network +11 points, interval -2 to +25, not yet a pass)
One extension, then we stop whatever it shows. Four engines on the same new seeds: general; Misty-studied; general with the opening rule (E10c, reward 40); both together. Studying Misty passes if the pooled difference (these seeds plus the first 79) has an interval above 0. The opening rule passes on the same test over these seeds.

# Queue, not started
1. Rewards for lowering our doubt about the enemy king and raising the enemy's doubt about ours.
2. Zugzwang measure: did the squeezed side still have a good quiet move, and would it be better off skipping its turn?
3. "Leave one false way out" against "take away every safe move".
4. Switching aims (safe, scout, provoke, squeeze, strike) against one fixed style.
5. Variants, in this order: sniper pawn (a pawn takes an unguarded rook from a distance: how far does a rook's worth fall, and how many pieces get tied to guarding?), secret queen, trophy chess (only captured rooks and bishops come back for the capturer; self-play), antichess (zugzwang measure only).

# E11 One false way out, or none? (written before running)
From Sun Tzu ("leave an outlet when you surround"), against Marko's zugzwang (take every safe move).
Exits = squares next to the enemy king not held by its own men. Closed = we attack it. False = we attack it only with pieces the enemy cannot see, so it looks safe and is not.
"Close all": reward for every exit we attack, seen or not. "False way out": the same reward, plus a bonus when every exit is attacked and exactly one of them looks safe. Same network, search, thinking time and opening rule (40). Weights picked on development seeds, then fresh seeds.
Main test, in fog: False way out against Close all, 800 games. Pass: score above 0.50, interval above 0.50. Same match with both sides seeing everything: we expect no gain there, because the trap needs fog.
Also reported, not a test: how often the boxed king steps out, how often we take it within 10 moves, with and without a false exit.
Alongside: on squeezed turns, how often the squeezed side would do better to skip its turn (by 50+ centipawns, one-move search on the true board), and how often it still had a quiet move that loses nothing (within 50 of skipping).
Claude's guess beforehand: 60% that the false way out does better in fog.

# E12 The whole plan against its parts (written before running)
Secure: castling study's settings (bonus 60 for castling, cost 60 for losing both rights, cost 20 per open line to our king while the enemy queen lives), on top of the opening rule. Find: reward for looking at squares where the network thinks the hidden enemy king may be (weight picked on development seeds). Squeeze: reward for closed king exits (40, from E11).
Each part alone, and all three together, against the engine with only the opening rule: 500 games each on the same fresh seeds. A part passes if its interval is above 0.50. The plan "adds up" only if the full plan also beats the best single part head to head, 600 games, interval above 0.50.

# E13 Switching aims, from Marko's Art of War skill (written before running)
E12 showed that chasing every aim at once does not add up (46.8%). Here only one aim is active at a time, and the engine picks it from what it knows itself. Translated into chess rules only:
- Chapter 4, be hard to beat first. SAFE while our king can still castle (first 12 moves, enemy queen alive) or when we are 2+ pawns behind: the castling study's settings.
- Chapter 13, advance knowledge. SCOUT when safe but no square holds the enemy king with odds of one half: reward for looking where it may be (40).
- Chapter 7, position before contact. STRIKE when the king is found and material is about level: king pressure doubled.
- Chapter 6, hit weakness. SQUEEZE when the king is found and we are 2+ pawns ahead: reward for closed king exits (40).
Separate part, chapter 4 and 6, "close our own weak points first": a cost for leaving a piece unguarded, weight picked on development seeds. Compared with "only take away safe moves", which is the E12 squeeze part (49.1%).
All sides have the opening rule. 1,000 games each on fresh seeds: switching; weak points; switching plus weak points. Pass: interval above 0.50. The timing itself gets credit only if switching also beats all aims at once head to head, 1,000 games, interval above 0.50.
The best passing version (highest score; if none passes, the opening rule alone stays) then plays Misty against the opening rule alone on shared new seeds. Pass there: paired difference with an interval above 0.

Result E13: switching 51.8% [49.1, 54.7], weak points 51.3% [48.4, 54.1], both 51.0% [48.2, 54.0]: none passes. Switching beats all aims at once, 54.1% [51.2, 57.0]. So by the rule above the opening rule alone stays.

# E14 Against Misty (written before running; replaces the last step of E13, because no version passed there)
Why still play: Misty takes our king early far more often than our own engine does, so king safety may be worth more against it than self-play shows, and the opening rule itself was only borderline there (+10.6 points, 0.0 to 21.2, 33 seeds).
Three versions on the same 60 new seeds (31000000 on), 200 guesses, Misty at 0.05 s: no rule; opening rule; opening rule plus switching aims. Two tests: (a) opening rule against no rule, pooled with the 33 earlier seeds; (b) switching against opening rule alone, new seeds only. Pass: paired difference with an interval above 0. We stop after this whatever it shows. Also reported: king lost by ply 35.

Result E14 (60 seeds a side, 3 games unfinished because of a crash and left out): no rule 20.8%, opening rule 28.0%, switching 26.7%. (a) opening rule: new seeds +6.8 points [-6.8, 19.5], pooled with the first 33 seeds +8.2 [-1.6, 17.4]: not passed. (b) switching against opening rule alone: -3.5 [-16.7, 9.6]: not passed. Reported only: king lost by ply 35 in 32%, 12% and 16% of games.

# E15 Hiding our own king (written before running)
Among our six best moves, take off w times the odds the enemy's network would give our king's true square after the move.
Ceiling version: uses the enemy's real memory, which a fair player never has. It only tells us how much hiding could be worth. Fair version: imagines what the enemy sees on three of our guessed boards and gives it no memory of earlier moves.
Weights 0.05, 0.15, 0.4 (in units of winning chances) on development seeds with the ceiling version, 240 games each. Then the ceiling and the fair version at the best weight, 1,000 fresh games each, against the move 7 engine. Pass: interval above 0.50. If the ceiling itself does not pass, hiding by this route is dropped. The enemy reads kings with the same network, so this favours hiding. Also reported: the odds the enemy gave our king, with and without hiding.

# E16 Looking further ahead (written before running)
The earlier test with 20 times more thinking time against Misty put all of it into more guessed boards (200 to 5,000), always one move ahead. So it said nothing about depth. An early check found two moves no better than one in fog (120 games).
Depth 1 = our move, then captures only. Depth 2 adds the enemy's reply, depth 3 our next move. To keep it affordable, depth 2 and 3 only look deeper at our eight best moves from the one-move search. All use 12 guesses and the move 7 rule.
The squeeze is now counted wherever the search stops (a cost per open square next to the enemy king), so a deeper search can plan it. Weight 10, 20 or 40 picked at depth 2 on development seeds, 240 games each.
Tests, 600 fresh games each: depth 2 and depth 3 against depth 1, plain (pass: interval above 0.50); squeeze against no squeeze at the same depth, for depths 1, 2 and 3 on the same seeds (pass: interval above 0.50).
Main question: does depth help the squeeze more than it helps the plain engine? Pass: squeeze gain at depth 3 minus squeeze gain at depth 1, same seeds, interval above 0. Cost in time per move is reported too.
The best version by score then plays Misty.

Result E15: ceiling 63.9% [61.5, 66.3], fair version 50.2% [47.2, 53.1]. The ceiling passes, the fair version does not. Follow-up written before running: the ceiling also learns from the enemy's memory whether our king is attacked right now. A version that only gets that one bit (king attacked: yes or no) on the same 1,000 seeds shows how much of the 64% is hiding and how much is simply not leaving the king to be taken.

# E17 Sniper pawn (written before running)
Exact rule, our reading of Marko's idea: a pawn may also take an enemy rook further along its two forward diagonals, any distance with nothing in between, as long as no enemy piece or pawn guards that rook. The pawn moves to the rook's square and promotes if that is the last rank. Everything else is normal chess. Alternatives we did not pick: shooting without moving, or along files.
Played with both sides seeing everything and with normal legal-move rules as in our engine (king capture wins), two moves ahead, four random opening moves.
Rook's worth: (1) one side starts without a rook, the other without a knight or without a bishop, in normal and in sniper chess, 1,000 games each. The rook is worth less if the side without the rook scores better under the sniper rule: difference with an interval above 0. (2) The rook value the engine plays best with: 500 against 400, 325 and 250 in both games, 1,000 games each.
Pawn's worth: one side starts a random pawn down, normal against sniper, 2,000 games each.
Guards: on every turn, how many pieces are the only guard of one of their own rooks, and what share of rooks is guarded, normal against sniper. Claude's guess: pieces tied to guarding cost more than rooks lost. We compare rooks sniped per game with the extra sole guards per turn; there is no pass mark because the two are in different units.

Result E16: depth 2 56.2% [52.4, 59.6] and depth 3 59.8% [56.0, 63.3] against depth 1: both pass. Squeeze (weight 10) against none at the same depth: 47.0% [43.4, 50.4], 50.8% [47.6, 54.3], 50.9% [47.3, 54.3]: none pass. Squeeze gain at depth 3 minus depth 1: +3.9 points [-0.8, 8.7], not passed. Cost per move at 12 guesses: about 2 times (depth 2) and 8 times (depth 3) that of depth 1.
Misty part, set before running: move 7 rule at depth 1 against the same at depth 3 with eight moves kept, both 200 guesses, 60 new seeds from 31,100,000. Pass: paired difference with an interval above 0.

Result E15 follow-up: told only whether the king would be attacked after the move, the engine scores 65.6% [63.0, 68.1], the same as the full ceiling. So none of the 64% was hiding. All of it was knowing when the king is attacked. Guessing that bit from three boards: 52.5% [49.7, 55.4], not passed.

Result E17: side without a rook against side without a knight: 39.1% normal, 49.3% sniper, difference +10.2 points [6.9, 13.8], passed. Against side without a bishop: 41.4% and 48.6%, +7.2 [3.6, 10.7], passed. Pawn down: 43.5% and 45.4%, +1.9 [-1.0, 4.8]: no sign that the pawn gains worth. Rook valued 400, 325, 250 against 500: normal 47.3, 43.8, 34.2%; sniper 50.9, 49.4, 45.1%. Rooks guarded 25.8% normal, 29.0% sniper; sole guards per turn 0.279 and 0.314; rooks sniped 0.26 a game.

Result E16, Misty: depth 1 23.2% [13.4, 33.9], depth 3 37.9% [25.9, 50.9], 6 games crashed and were left out. Paired over 54 seeds: +13.0 points [-0.9, 27.8]. Not passed, narrowly. Time per move 35 ms and 599 ms.

Note on E10 to E16: the risk study found that net1 learned from games before the move 7 rule, when our engine almost never castled, and so still expects the enemy king at home. In self-play with the rule it is right 21% of the time when it is 45 to 95% sure of the king's square. Every test here that hunts for the king (find, scout, strike, squeeze) used net1 and could have been held back by this. A retrained network (engine/nets/net2.npz) is being tested there. Rerun those tests with it if it holds up.

# E18 The new network, net2 (written before running)
net2 is net1 trained further by the risk study on 4,800 self-play games with the move 7 rule. It passed there at one move ahead: 56.4% [55.0, 57.7], 4,000 games.
(a) Depth 3 (eight moves kept), 12 guesses: net2 against net1, 600 fresh games. Pass: interval above 0.50.
(b) King hunt redone with net2 on both sides, one move ahead, against the move 7 rule alone, 1,000 fresh games each: reward for looking where the king may be (40); switching aims (E13 settings); guessed king danger (E15, sight only, 0.15). Three tries, so each needs a 98.3% interval above 0.50; the 95% interval is shown too.
(c) Misty: net2 at depth 3, 200 guesses, on the same 60 seeds as E16 (31,100,000 on) against the saved net1 depth 1 and depth 3 games. The seeds are not fresh for the engine but no setting was picked on them. Pass for the package (net2 + depth 3) against net1 depth 1: paired interval above 0. net2 against net1 at depth 3 is reported only.

Result E18: (a) net2 against net1 at depth 3: 56.6% [52.9, 60.2], passed; net2 is the default from here. (b) With net2: find 51.5% [48.7, 54.2], switching 50.0% [47.1, 52.8], guessed danger 50.2% [47.3, 53.2]: none pass, so the old network was not the reason they failed. (c) Misty: net2 depth 3 36.2% [25.0, 47.4], 2 of 60 games crashed. Against net1 depth 1 +14.8 points [-0.9, 30.6] over 54 seeds: not passed, narrowly. Against net1 depth 3 -3.6 [-22.3, 15.2]: no difference seen.

# E19 Secret queen (written before running)
Rule, checked against a public rules page (lwsed.com/tools/secret-queen/how-to-play): each side secretly has one pawn that may move as a pawn or as a queen. Pawn-like moves keep the secret; the first queen-like move reveals it and it stays a queen. The normal queen is also there. Our choices: the pawn is picked at random, the king is taken instead of mated and there is no check, so checks don't reveal anything; a captured or promoted secret pawn is revealed to both.
Everything else is visible (no fog). Both sides look two moves ahead and average over which enemy pawn may be the secret one.
Question: can the disguised pawn be picked out from how its owner treats it, better than from position alone?
"How it is treated" = for every enemy move, how sensible that move would be if this pawn were the queen, from a two-move search, summed over the game. "Position alone" = a fitted model on where each pawn stands now (file, how far it has moved, guards, attackers, how many squares a queen would reach from there).
E19a Pass: adding treatment to position lowers the guessing error in bits on held-out games, interval above 0 (by game). Trained on 3,000 games, tested on 1,000 others.
E19b Pass: a player that uses the treatment odds beats one that treats all pawns as equally likely, 1,000 fresh games, interval above 0.50. A player told the answer gives the ceiling.
E19c Also reported: how often the secret pawn is captured by accident, and how the odds grow with move number. The fog version comes later, only if E19a passes.

E19 addition, before any main run: a speed run of 40 games showed both sides reveal the secret queen within the first few moves, because the engine assumes the enemy already knows. So there was nothing to detect. We add a price for revealing (in winning-chance units; taking the king is free) and pick the strongest of 0.1, 0.2, 0.35, 0.5 against no price, 400 development games each. That price is then used by both sides, and the watcher assumes it.

Development result: prices 0.1, 0.2, 0.35, 0.5 score 62.5, 68.5, 69.6, 68.6% against no price. Price 0.35 picked. E19d, set now: price 0.35 against none, 1,000 fresh games, pass if the interval is above 0.50.
Fitting (E19a): conditional logit over the pawns still in play, on seeds 196,000,000 (3,000 games), tested on 197,000,000 (1,000 games); position features squared or one-hot where useful, light ridge; treatment adds the two temperature sums. Rows from move 4 to 40 plies and up to when the secret is out.

E19b details, set before running: the watcher uses the colder temperature (0.03) unfitted. Report only, 300 games each: how well the watcher does when it is wrong about its opponent, assuming price 0.35 while the owner uses 0.1, and assuming a two-move search while the owner looks one move ahead.

Result E19. (d) Price 0.35 against none: 70.5% [67.8, 72.9], passed; the secret comes out around ply 15 instead of ply 4. (a) 9,664 turns in 906 test games with a turn to score: equal odds 2.75 bits, position 2.64, position plus treatment 1.84. Treatment adds 0.80 bits [0.73, 0.86], passed. Top guess right 24% from position, 51% with treatment, chance 15%; by ply 6-12 27%, 12-18 34%, 18-26 49%, 26-40 66%, later 78%. (b) Player that watches treatment 62.7% [60.2, 65.3] against equal odds, passed; told the answer 74.1% [71.8, 76.4]. Wrong about the owner's price: top guess right 45%; wrong about its search depth 45% (right about both: 49%). (c) Of 8,000 secret pawns, 6,160 were used, 158 were captured while hidden, 2 promoted as pawns and 1,680 never came out.
Limit: the owner is our own engine, so its moves are what the watcher expects. A person will be harder to read.

# E20 Trophy chess (written before running)
Rule, Marko's version of Crazyhouse: a captured rook or bishop joins the capturer, who may later put it on any empty square instead of making a move. Pawns, knights and queens don't come back. A promoted piece that is captured comes back only if it is a rook or bishop. Everything is visible. A piece in hand counts as much as on the board. Both sides look two moves ahead.
Question: are rooks and bishops guarded more, and are even trades avoided, compared with normal chess? 1,500 games each on the same seeds.
Guarding: share of own rooks and bishops guarded at the end of the owner's own move, from move 5. Pass per piece: trophy minus normal, interval above 0 (by game).
Even trades: whenever a side can take a guarded rook with a rook, or a guarded bishop with a bishop or knight, how often it does. Pass: lower in trophy chess, interval of the difference below 0. Knight for knight is the comparison that the rule does not touch directly.
Also reported: a side without a rook against a side without a knight, 1,000 games, normal and trophy; and drops per game.

Result E20: rooks guarded 28.4% normal, 30.4% trophy (+2.0 points [1.0, 2.8]); bishops 63.7 and 67.7% (+4.0 [3.1, 5.0]). Both pass as set. But knights, which never come back, rose more: 72.6 to 80.3% (+7.7 [6.7, 8.6]). So this looks like a general effect of a sharper game with more pieces around, not players protecting what can be captured and reused. Even trades: rook for rook 40.0 and 39.8% (-0.2 [-3.9, 3.7]), not passed; bishop 35.2 and 29.8% (-5.4 [-7.5, -3.4]), passed, but knight for knight fell as much, 33.1 to 26.3% (-6.7 [-10.5, -2.8]). Side without a rook against side without a knight: 40.0% normal, 53.9% trophy [51.0, 57.0]. Games got shorter (99 to 67 plies), draws fell from 21 to 4%, 6.3 drops a game.
An even trade gives both sides a piece in hand, so by itself it changes nothing. That fits rooks showing no change.

# Antichess: skipped
It was only meant to check the zugzwang measure, and the labelled Lichess puzzles already did that (20 to 28% of zugzwang puzzles found, 1% false alarms). It needs its own engine because captures are forced and losing everything wins, and its results would not carry over to fog chess.

# Next idea from E19, not started
In fog, weigh each guessed board by how sensible the enemy's seen moves would be on it, the same way the secret queen was found.

# E21 Find the hidden king from the enemy's moves, in fog (written before running)
Prior work read first: inverse planning (Baker, Saxe, Tenenbaum 2009), Bayes' Bluff (Southey and others 2005), an unweighted particle filter in reconnaissance blind chess (Clark 2021, abstract only), and InfoChess (Murphy 2026), where players are scored on guessing the enemy king. Obscuro does not weigh positions by how sensible the enemy's moves are. It samples them uniformly and names an opponent model as future work.
Method. After each enemy move, for each square where the network puts at least 1% odds on the enemy king (at most 8 squares), we guess 6 boards with the king there, as things stood before the move. On each board our own one-move search scores every enemy move. The evidence for that square is the chance of what we saw: the exact move if we saw it start and land, only the start, only the landing, a capture on a known square, or nothing. The enemy is taken to see only what its guessed pieces see. The logs of the evidence are added to the network's log odds with weight b, and older evidence fades by a factor g a turn.
b, g and the search temperature are fitted on 1,000 training games and then frozen.
E21a King: bits saved on the true square over net2 alone, 1,000 fresh self-play games with the move 7 rule, king hidden. Pass: interval above 0 (by game).
E21b Threats, Marko's question again: the evidence from one reply, after we newly attack a visible piece worth a knight or more, against ordinary moves. Pass: threats give more bits, matched on move number, interval above 0. Claude's guess: it may work now.
E21c Opponents it was not built on, same frozen settings: an enemy that looks three moves ahead, the squeeze style, one that never learned (guesses hidden pieces at random), one that only grabs material, and Misty (our saved games: replayed, from our side only). Reported for each with interval. "The edge holds" for an opponent if its interval is above 0. Misty is the main one.
E21d Games: the engine with the improved king odds against the same engine without them, one move ahead, 1,000 fresh games. Pass: interval above 0.50. Then Misty only if this passes.

E21 change after the training games, before any test result was read: six guessed boards gave +0.003 bits, 40 boards +0.008, and even with everything but the king taken from the true board only +0.009. So the noise was real but the ceiling is low. We use 40 boards, refit on training games, and add the enemy queen as a second target with its own fit (same method and tests as E21a), because a queen's moves should say more about where it stands.

E21 bug found by a positive control, still before any test result: the evidence was tied to where the king stood before the enemy move, so whenever the king (or queen) itself moved it pointed at the square it had just left. A control run with every move fully visible showed this at once (it made the guess worse). Fix: carry each guess to the square where the piece stands after the move, and compare "sensible" moves with "any legal move" that fits what we saw. All numbers above this line for E21 are void.

Result E21 (settings frozen on 400 training games: fading 0.7, coldest temperature, weight 0.2 for the king and 1.3 for the queen). See ev_test.log for every number.
king own engine, bits saved +0.0025 [+0.0018 +0.0031] 73939 turns
   after a threat +0.0004 [-0.0000 +0.0009] 9612 | after an ordinary move +0.0012 [+0.0009 +0.0015]
   threat minus ordinary, matched on move number -0.0003 [-0.0008 +0.0003]
   deep -0.0056 [-0.0085 -0.0030] 9601 turns
   squeeze -0.0046 [-0.0075 -0.0018] 9481 turns
   unlearned -0.0017 [-0.0041 +0.0006] 7912 turns
   greedy -0.0001 [-0.0012 +0.0010] 4984 turns
   misty -0.0126 [-0.0169 -0.0086] 22666 turns
queen own engine, bits saved +0.0059 [+0.0032 +0.0085] 43545 turns
   after a threat +0.0044 [+0.0006 +0.0083] 6122 | after an ordinary move +0.0022 [+0.0011 +0.0033]
   threat minus ordinary, matched on move number +0.0022 [-0.0017 +0.0064]
   deep +0.0036 [-0.0026 +0.0099] 5277 turns
   squeeze +0.0014 [-0.0065 +0.0089] 5147 turns
   unlearned -0.0064 [-0.0131 +0.0004] 4912 turns
   greedy -0.0058 [-0.0094 -0.0024] 2456 turns
   misty -0.0034 [-0.0095 +0.0019] 12173 turns
E21a passes for both pieces, but the gain is about a thousandth of the doubt that is left (2 bits for the king). E21b fails for both. E21c: no opponent it wasn't built on shows a gain; for the king it makes the guess worse against Misty, the deeper engine and the squeeze style. E21d not played: a gain this small can't move the score (knowing the king's exact square is worth 10 points, 2 bits of doubt), and it turns negative against Misty.
Why it worked for the secret queen and not here: there, everything else was visible and the secret changed the owner's best move. Here even a control that knew every other piece gained almost nothing for the king, because most good moves are good wherever the king stands. The network also already knows much of what the moves say.

# E22 Sensing danger to our own king (written before running)
A separate network of the same shape learns one thing: after this move of ours, can the enemy take our king? It sees only what we see and remember before the move, with our move made on it. Trained on self-play positions of the current engine (net2, move 7 rule), on moves from the engine's own best six.
E22a Is it better than what we do now? Now = the share of 32 guessed boards on which the king is attacked. On 1,000 fresh games: bits saved over that share (calibrated on training games). Pass: interval above 0 by game.
False alarms: at the warning level where the two catch the same share of real dangers (half), how many warnings are false, and how many safe moves get a false warning. Reported for both.
E22b Games: score of a move = (1 - w p) x score - w p, for the best six moves, where p is the danger; w from 0.3, 1, 2 on development seeds at one move ahead (400 games each). Then 1,000 fresh games at one move ahead, and 600 at three. Pass for each: interval above 0.50.
Playing too passively would show up as: more draws, longer games, or fewer captures. Reported.
E22c Misty, only if E22b passes at three moves ahead: same 60 seeds as E16 and E18 plus 60 new ones from 31,200,000, with and without, paired. Pass: interval above 0.
Ceiling from E15: knowing the answer for free scored 65.6%.

E22 note: the first network (5 passes over the training moves) had learned them by heart: 0.098 bits on held-out moves against 0.072 for the share of guessed boards. It fails. Next, chosen without the test games: fewer passes, the odds fitted on a training file kept out of training, and the network used together with the share. Also tried: the share of 200 guessed boards instead of 32, with no search on them, which costs little.

Fewer passes plus the share: 0.0690 bits against 0.0716 for the share alone, false warnings 28% against 34% at the level that catches half the dangers. Better, but small.
Next idea, from Marko's "know what they wouldn't do": the enemy did not take our king on its last turn, so nothing attacked it then. A guessed board on which our king is already attacked now is only possible if the enemy's last move created the attack. Our guesses ignored this. So weigh each guessed board by: 1 if the king is not attacked now; L1 if one piece attacks it and that piece is the one we saw land; L2 if one attacks but we saw another piece land; L3 if one attacks and we did not see the last move; L4 if two or more attack. L1 to L4 fitted on calibration games, 200 boards. Same tests as before (E22a to c).

Result E22a (1,000 fresh games, 75,468 moves, 1,612 of them leaving the king open to capture): weighed 200 boards 0.0696 bits against 0.0768 for 32 boards, saves 0.0072; plain 200 boards save 0.0043 [0.0032, 0.0054]; the "enemy did not take our king" weights save another 0.0029 [0.0023, 0.0035]; the trained network adds only 0.0003 [0.0001, 0.0004] on top and is dropped. Fitted weights 0.51, 0.05, 0.39, 0.16. When half the dangers are caught, 31% of warnings are false (39% with 32 boards) and 0.49% of safe moves get a false warning (0.69%).
For E22b the danger p is this weighed share for the best six moves. Everything else as set above.

Result E22b. Development, 400 games each: weights 0.3, 1, 2 score 51.2, 51.1, 51.9%; 2 picked. One move ahead, 1,000 fresh games: 54.1% [51.2, 56.9], passed; draws 10%, 81 plies. Three moves ahead: see dplay3.log.
600 0.535 [0.502 0.570] draws 0.08 plies 79 our king lost by ply 35: 0.02, theirs 0.05 102s

Result E22b, three moves ahead: 600 fresh games, 53.5% [50.2, 57.0], passed narrowly.
Result E22c, Misty, 120 seeds, 5 games a side crashed: with the danger sense 47.0% [38.7, 55.7], without 39.1% [30.9, 47.4]. Paired over 110 seeds +7.3 points [-4.5, 19.1]: not passed. King lost by ply 35: 9% and 14%. 720 ms a move against 692.
The danger sense is on by default from here (danger=2, dnet=-200), because it passed both tests against our own engine.

# E23 Men attacked more often than guarded, hidden attackers included (written before running)
A lead from the Art of War study (studies/art-of-war/STEP2.md): at equal material, the side with more of its men attacked more often than guarded lost more. E13's cost for unguarded pieces looked only at what we could see. Here, on every guessed board after our move, we add w x (value of the enemy's such men minus the value of ours), kings left out.
On top of the current best engine (net2, move 7 rule, danger sense). w from 0.05, 0.15, 0.3 on development seeds, one move ahead, 400 games each. Then 1,000 fresh games at one move ahead and 600 at three. Two tests, so each passes only if its 97.5% interval is above 0.50; the 95% one is shown too. It may be redundant at three moves ahead. Misty only if it passes at three.

Result E23: development, weights 0.05, 0.15, 0.3: 56.2, 54.9, 51.4%; 0.05 picked. Fresh games: one move ahead 51.2% [47.9, 54.3], three moves ahead 48.7% [44.8, 52.6] (97.5% intervals). Neither passes. The development score was luck. Off by default, Misty not played.

# E24 Our engine against Stockfish 16 (asked for by Marko; written before running)
Match 1, normal chess, both sides see everything. Our side: the same search and evaluation, given the true board, one board instead of 32 guesses, highest score wins, with the move 7 rule. No guessing, no danger sense, so this tests the chess underneath, not the fog skill. Two versions: three moves ahead (as it plays in fog) and five (about what the time saved on guessing buys). Rules that differ: our search has no check, it just sees the king being taken. So only moves that are legal in normal chess are offered at our own move (python-chess is the referee), checkmate, stalemate and repetition are recognised one move deep, and we count how often its own first choice was illegal. Stockfish: its limited strengths (UCI_Elo 1320 to 2500) and full strength, 0.1 s a move, 1 thread. Those ratings were set by Stockfish's authors at longer time limits, so ours is only a rough computer-list number, not a Chess.com one. 2 random opening moves, colours swapped.
Match 2, fog, fair: Stockfish's side has only its own sight and memory. The same guesser (net2) draws possible boards for it, full-strength Stockfish scores every move on each board, and the move with the best average (tanh(cp/600), as ours) is played. A move that normal chess forbids on a guessed board counts as lost there. If it can take our king it does. Ours: the Strong level of the page (3 ahead, 32 guesses, move 7 rule, danger sense). 200 games with about equal time a move, 100 with Stockfish given several times more.
Match 3, fog, unfair: Stockfish sees the true board. We see fog. 100 games. Its lack of king-capture rules is handled the same way; if it is checkmated it plays any move.
Control: both our versions against a player making random moves, 100 games each.
Verdict rule. Works = no illegal moves or crashes, and 95%+ against random moves in both games. Decent at normal chess = breaks even at 1320 or above. Strong at fog = scores above 50% against fair Stockfish at equal time, interval above 0.50.
Seeds 217,000,000 on.
Speed fix during E24: the normal chess move choice now gives up early on moves that can't be best (same choice on 24 of 24 test positions, about 4 times faster at 4 ahead). The first 14 games at five ahead against 1320 were stopped for this and are not counted.

# E25 Where do we have the upper hand in normal chess? (asked for by Marko; written before looking at any position)
Games: our side five moves ahead against Stockfish held to 1850, about where we break even (the first plan said 1700; changed after the E24 score against 1900, before any position was judged): 200 fresh games, seeds 218,000,000 on. Judge: full Stockfish 16, depth 12, on every position after the 2 random moves. For each move, the winning chance it gives away, 1/(1+10^(-cp/400)) before minus after, for whoever moves. Positions where one side is past 95% are left out. Edge = what they give away per move minus what we give away. Both sides move in the same kinds of positions, so the comparison is fair.
Kinds (position before the move): opening (first 24 plies), endgame (6 or fewer pieces besides kings and pawns on the board), middlegame (the rest); open (two or more files without pawns), closed (two or more pairs of pawns locked head to head on files c to f, and not open), mixed; queens on, queens off; castled: both, only us, only them, neither. 12 kinds.
Also described, not tested: how often each side wins once it is clearly ahead (first time past 75%).
A strength = edge above 0 and higher than in all other positions. Found on half of the game pairs if both hold at 99.6% (12 kinds), then confirmed on the other half at 95% divided by the number carried over. Resampled by pair of games. The same is done for weaknesses (edge lower than elsewhere).
If one is confirmed, one change that steers towards it (strength from development games, seeds 219,000,000), then 400 fresh games against the same Stockfish with and without it, same openings (seeds 220,000,000). Pass = paired gain with a 95% interval above 0.
What it can't show: this Stockfish weakens itself by picking worse moves on purpose, so a strength against it need not be one against people.
Referee fault during E24: python-chess calls a draw when a third repetition is only possible on the next move. All 88 normal chess draws were called that way. Fixed to need the repetition on the board, and those 88 games were played on from where they stopped. The first E25 plan and games are not affected (E25 started after the fix).

Result E25: 200 games against 1850, score 40.5% [34.0, 47.2], 13,182 judged moves. We give away 4.23 points of winning chance a move, they 3.85. No kind of position passed as a strength in the first half, so nothing to confirm. One weakness passed in the first half, neither side castled yet (edge -1.27, -1.30 against elsewhere); in the second half its sign held (-0.86) but not clearly against elsewhere (-0.47 [-1.07, 0.10]), so not confirmed. Clearly ahead (75%), we score 67% from there and they 74%.
A lead seen afterwards, so not a result: with queens off we are level (+0.12 and +0.06), with queens on behind (-0.48 and -0.69).

# E25b That one lead, on new games (written before playing them)
300 fresh games, five moves ahead, against 1700 (our measured break-even), seeds 218,500,000 on, same judge. Two questions, each at 97.5%: 1. is our edge with queens off higher than with queens on? 2. is our edge lower before either side has castled than elsewhere? If 1 passes: add a reward for having queens off (weights 20, 50, 100 on 100 development games each, 219,000,000), then the 400-game paired test already set out. If it fails, no upper hand was found and we stop there.

Cut during E24: Stockfish with about 15 times our time a move is slow (2.3 s a move), so that match stops at 40 games instead of 100. Decided after 12 games for time alone.

Result E24. No crashes; 0 illegal moves played, but in 51 of about 4,250 normal chess moves (1.2%) at three ahead our search's own first choice was illegal in normal chess and the legal filter replaced it.
Random moves: 100/100 normal at three and at five ahead, 98/100 fog. Normal, five ahead: 1320 75.0% [66.5, 82.5], 1600 58.5% [49.0, 67.5], 1900 44.0% [35.0, 53.5], full strength 0 of 40. Three ahead: 1320 55.5% [47.0, 64.5], 1600 26.5% [19.0, 34.0]. Break-even on Stockfish's scale with the E25 games pooled in (depth, level, 95%): 3 level where we break even 1386 [1339. 1434.];5 level where we break even 1745 [1719. 1771.];
Fog, Stockfish on guessed boards: about equal time (24 boards, depth 5, 194 ms against our 170) 36.5% [30.2, 43.0] over 200; about 15 times our time (32 boards, depth 8) 52.5% [38.6, 65.9] over 40. Stockfish seeing all: 0 of 100.
Fog losses to fair Stockfish: 64% with us 3+ pawns behind when the king fell, 22% level, 15% ahead; 89% to a piece we could not see.
Verdict by the rule: works yes; decent at normal chess yes; strong at fog no.
Result E25b: 300 games against 1700, 57.5% [52.2, 63.0], 18,417 judged moves. Queens off against on: +0.21 [-0.42, 0.93], fails. Neither castled against elsewhere: -0.33 [-0.81, 0.15], fails. No upper hand by kind of position, so no steering change was made. Clearly ahead, we score 75% from there and they 60% (at 1850 it was 67% and 74%).

# E26 A position judge learned from Stockfish (written before running)
E24 showed our guesses are good enough and our choice of moves is the weak part. So: keep the hand-made evaluation and add a small network that learns the difference to Stockfish 16's score. Input: which piece stands where, seen from both sides (768 numbers each, shared weights, 128 hidden each), output in centipawns, held to +-600.
Data: fog self-play with the current engine one ahead (seeds 221,000,000 on), 6 random opening moves. From each turn: the true board, a guessed board, and each of these after one random move, so odd boards are in it too. Scored by Stockfish with 1,500 nodes. Dropped: a king that can be taken at once, checks, and positions where Stockfish's best move is a capture (our search settles those itself). About 1 million positions. Games are split: 1 in 20 held back.
Gate a: on held-back games the squared error of the winning chance (1/(1+exp(-v/300))) must fall by at least 20% against the hand-made evaluation with its best scale.
Then in fog, on top of the current best (net2, move 7 rule, danger sense): weight of the network 0.5 or 1, picked on 400 development games one ahead (222,000,000). Fresh games: b. 1,000 one ahead (222,100,000), c. 600 three ahead (222,200,000), same settings otherwise. Each passes if its 97.5% interval is above 0.50. The new version may be slower; the time a move is reported.
d. Replay of the fair fog match against Stockfish (24 boards, depth 5): 200 fresh seeds (223,000,000), once with and once without the judge. Passes if the paired gain has a 95% interval above 0. Played only if c passes.
Also shown, not a pass mark: normal chess against Stockfish at 1700.
It stays a separate version until c passes. Nothing here is trained on Marko's games, the sealed set, or anything but chess positions.
Before the data run: 700 nodes instead of 1,500 and three guessed boards a turn instead of one, for speed.

Result E26a: 1,024,178 positions, 49,960 from held-back games. Squared error of the winning chance 0.01305 by hand (0.01294 at its best scale), 0.00722 with the network, 44% lower. Passed.
Result E26b, c: development 52.5% at weight 0.5, 49.4% at 1; 0.5 picked. One ahead, 1,000 fresh games 51.1% [48.0, 54.4]: not passed. Three ahead, 600 fresh games 55.9% [51.6, 60.3] (97.5%): passed. The judge costs about 40% more time per position looked at. So d is played.
Result E26d: Stockfish on guessed boards, 200 seeds each: 49.3% with the judge, 37.5% without. Paired gain +11.8 [3.5, 20.0]. Passed. Same time a move as before (about 150 ms v 170 to 180). The judge (weight 0.5) joins the best version. Normal chess against Stockfish at 1700 was replaced by the Maia rating run.
Rating run (2026-12-22): fog ladder and normal chess against Maia, see RATINGS.md. Against Misty with 32 guesses: 38.2% before the judge (119 games, 1 crash), 51.3% with it (120). In normal chess the judge made no clear difference (3 ahead +36, 5 ahead +4 points on Maia's names, ranges overlap).
Normal chess ratings filled in on 2026-12-24 with the Maia bots' Lichess blitz ratings, see RATINGS.md.
