# Art of War to chess

Sun Tzu's book has 385 numbered lines. 104 (27%) fit ordinary chess, 27 (7%) fit only in fog of war chess, and 254 (66%) don't fit.

A line fits only if it has a chess rule or concept behind it and something we can count in a game. Every line was labelled twice, the second time more strictly. The passes agreed on 94% of lines, and the stricter label won each time. Both passes were Claude's, so this is not an independent check.

| Chapter | Fits | Only in fog | Doesn't fit |
|---|---|---|---|
| 1. Laying Plans | 7 | 3 | 16 |
| 2. Waging War | 3 | 0 | 17 |
| 3. Attack by Stratagem | 11 | 0 | 7 |
| 4. Tactical Dispositions | 8 | 1 | 11 |
| 5. Energy | 10 | 2 | 11 |
| 6. Weak Points and Strong | 19 | 8 | 7 |
| 7. Maneuvering | 11 | 2 | 24 |
| 8. Variation in Tactics | 4 | 0 | 10 |
| 9. The Army on the March | 3 | 3 | 39 |
| 10. Terrain | 13 | 0 | 18 |
| 11. The Nine Situations | 15 | 1 | 52 |
| 12. The Attack by Fire | 0 | 0 | 22 |
| 13. The Use of Spies | 0 | 7 | 20 |

Chapter 6 carries the most: 27 of its 34 lines map. Chapter 12, on fire, maps to nothing. Chapter 13, on spies, matters only in fog, where knowing the enemy king's exact square was worth about 10 points.

## Where Sun Tzu and zugzwang meet

36 lines support the squeeze and 17 pull against it.

- **The strongest support is 6.4:** "if quietly encamped, he can force him to move." Chess gives this for free, because players must alternate moves and nobody may pass (FIDE 1.2 and 1.3).
- **10.6 describes mutual zugzwang:** ground where "neither side will gain by making the first move."
- **Chess forbids the advice in 11.17, 12.17 and 12.19.** Those lines say to stand still when moving gains nothing. Zugzwang works because chess takes that choice away.
- **7.36, leave an outlet, rests on a reason chess lacks.** Trapped soldiers fight harder (11.23 to 11.28, 11.51), but trapped pieces don't. Chess has two reasons of its own. Taking away every legal move without check is a draw (FIDE 5.2.1), and our fog engine also scores no legal moves as a draw. In fog, an exit can also look safe when it isn't. The engine study tried that second idea: 50.4%, range 47.9 to 53.1, so no real difference.
- **The real conflict is time.** Sun Tzu wants speed (2.5, 2.6, 11.19) and calls siege the worst policy (3.3 to 3.5). A slow squeeze has to earn its place against an early strike.
- **True zugzwang may be too rare to learn from.** In 21,491 turns of fog self-play, the share of positions where a side would rather skip its turn rounded to zero. That test is still being checked against known zugzwang puzzles. Fewer safe moves is the more practical signal.

## What the games showed

We tested 23 counters on 80,000 practice games between people, and 27 on 3,000 fog games of our engine against itself. Then we scored the ones carried forward once on games nobody had looked at (60,000 and 3,000). The question each time: with the known score and material equal, does the counter still tell us who wins?

| Principle | Where | Points per 100 games, one typical step | Verdict |
|---|---|---|---|
| Don't leave pieces attacked more often than guarded (1.24, 6.7, 6.30) | Fog | 2.4 | Confirmed |
| Know where his men are (3.18, 13.2, 13.4) | Fog | 2.0 | Confirmed |
| Be first on the field (6.1) | Ordinary | 0.6 | Repeats on new games, but too small and too close to the next three to pass our rule |
| Hold the centre, keep safe moves, free your pieces (10.3, 6.2, 11.15) | Ordinary | 0.5 to 0.6 | The first two repeat; same story as 6.1 |

- **The squeeze:** having more safe moves than the enemy helps people a little. We can't separate it from simply having active, developed pieces.
- **King exits (7.36):** open or closed made no difference we could see. Neither the squeeze nor Sun Tzu's outlet wins that argument.
- **Local majority and two fronts:** no clear effect beyond the score. I had expected local majority to be the strongest.
- **Sun Tzu's ranking (3.3):** the order did not hold.
- **Going with winning isn't causing it.** The engine studys already tried simple rewards for scouting and a cost for unguarded pieces, and neither passed. A better network for guessing hidden pieces did pass (56.4%).
- **Tried in the engine on 22 December:** count pieces attacked more often than guarded, ours and theirs, with likely hidden attackers included. It did not pass: 51.2% over 1,000 games one move ahead (97.5% interval 47.9 to 54.3) and 48.7% over 600 games three moves ahead (44.8 to 52.6).

## What can be counted

| Measure | What is counted | Do we have it? | Needs fog |
|---|---|---|---|
| Safe moves | Moves that do not lose material at once: ours minus theirs | Yes. Predicted the winner beyond material | no |
| Pass test | How much better the side to move would be if it could skip its turn; and whether it still has a harmless quiet move | Yes, but it fired in about 0% of 21,491 fog turns. The engine study is checking it against known zugzwang puzzles | no |
| King exits | Squares next to the enemy king that are open, closed, or only look safe | Yes. Tried as a reward, no gain | no |
| King safety | Castled or not, open lines to the king, attacked squares around it: ours against theirs | Yes. Passed as a reward against the plain engine | no |
| Development | Knights and bishops off their first squares plus castling at move 10: ours minus theirs | Partly | no |
| Loose pieces | Value of men attacked more often than guarded: theirs minus ours | New | no |
| Local majority | Attackers minus defenders at the target when the first capture lands there | New | no |
| Stretched defenders | Enemy men that are the only guard of two or more attacked men | New | no |
| Forcing moves | Share of our moves that create a new threat to win material or the king: ours minus theirs | New | no |
| Two fronts | Turns with live threats at least four files apart; captures on the side away from the previous threat | New | no |
| Bait that paid | A man worth a pawn or more is given and taken, and we have more back within six turns | New | no |
| Poisoned captures | Captures that cost the taker more within four turns: theirs minus ours | New | no |
| Cut-off pieces | Value of pieces with no safe move: theirs minus ours | New | no |
| Stranded advances | Unguarded men past the middle of the board: theirs minus ours | New | no |
| One-way moves | Pawn moves in front of our own king, and castling rights lost without castling | Partly | no |
| Key squares | Control of the four centre squares and open files: ours minus theirs | New | no |
| Mutual cover | Share of our men guarded by another; share of captures answered by a recapture | New | no |
| Trades | Equal exchanges made while ahead against while behind | New | no |
| Time to convert | Turns from the first three-pawn lead to the win, and share of such leads lost | New | no |
| Chances taken | Share of free captures offered that we take | New | no |
| Predictability | How well a model trained on a player's earlier games guesses the next move | Partly | no |
| Depth | Moves searched ahead. A player setting rather than a feature of a position | Yes. Checked | no |
| Mistakes | Share of moves that lose a pawn or more by a deeper search. Control only | New | no |
| Our doubt | How unsure our network is about the enemy's hidden men and king | Yes | yes |
| Their doubt | How many of our men and whether our king are hidden from them | Partly | yes |
| Unseen strike | Captures by a man the victim could not see on the turn before | New | yes |
| Scouting | Hidden squares newly seen per turn, whether the scout survives, and the material and development it cost | Partly | yes |

## Lines that fit

### 1. Laying Plans

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 1.12,14 | Compare both sides point by point to forecast the winner | Position evaluation | All of them together |  | This is step 2 itself: fit the winner from the differences |
| 1.18-19 (fog only) | Hide your strength and your distance | Ordinary chess shows the whole board to both sides | Their doubt, Unseen strike |  |  |
| 1.20 | Offer bait, then strike | Sacrifice, decoy | Bait that paid |  | Feigned disorder works only in fog |
| 1.21 | Prepare against a secure enemy, evade a stronger one | Avoid trades when behind in material | Trades, King safety |  |  |
| 1.23 | Give him no rest; separate his forces | Initiative (Capablanca 20); cutting off pieces (Capablanca 24) | Forcing moves, Cut-off pieces | Supports |  |
| 1.24 | Attack where he is unprepared | Undefended pieces | Loose pieces, Unseen strike |  | The surprise half needs fog |
| 1.25 (fog only) | Do not reveal the plan beforehand | Hidden pieces | Their doubt |  |  |
| 1.26 | More calculation wins | Search depth | Depth |  | Already checked: one move deeper scored 82 to 88% |

### 2. Waging War

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 2.5-6,19 | Finish quickly; long wars help nobody | Trade down once clearly ahead (Chess strategy, Wikipedia); draw limits (FIDE 9.3, 9.6.2) | Trades, Time to convert | Conflicts | Only the draw limits and new mistakes punish delay. Patience is allowed in chess |

### 3. Attack by Stratagem

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 3.2,6-7 | Break his resistance without fighting | Zugzwang, domination, resignation (FIDE 5.1.2) | Safe moves, Pass test | Supports | Also count wins with few captures. Closest line to the squeeze style |
| 3.3 | Best: spoil his plan. Then: keep his forces apart. Then: fight. Worst: siege | Prevention, cutting off pieces, exchanges, storming a castled king | Safe moves, Cut-off pieces, Trades, Local majority | Supports | A ranking that can be tested directly |
| 3.4-5 | Sieges are slow, and storming in anger loses a third of the men | Storming a well-guarded king | Local majority, King safety | Conflicts | A long blockade is a kind of siege, so a slow squeeze needs its own evidence |
| 3.8 | Ten to one surround, five to one attack, two to one divide | Local majority | Local majority |  | The ratios themselves can be fitted |
| 3.9-10 | Do not fight when weaker | Trade when ahead, not when behind | Trades |  | Chess Strategy (Wikipedia) says the same |
| 3.17 | Five essentials: when to fight, handling any odds, unity, readiness, no meddling | Trading choice and readiness only | Trades, Development |  | Unity and meddling do not fit |
| 3.18 | Know the enemy and yourself | Studying an opponent's habits; in fog, also his hidden pieces | Predictability, Our doubt |  | In fog, knowing an opponent's habits was worth +7 points, but -8 when the habits changed |

### 4. Tactical Dispositions

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 4.1-3 | First be unbeatable, then wait for the enemy's opening | King safety first | King safety, Loose pieces | Supports | The safety half scored 57.4% in fog against the plain engine. Sun Tzu waits for the opening; zugzwang manufactures it |
| 4.5-6,15 | Attack only once you are already stronger | Build the advantage first, then attack | Local majority | Supports | Compare attacks begun with and without a local majority |
| 4.7 (fog only) | Hide completely in defence, strike from nowhere in attack | Hidden pieces | Their doubt, Unseen strike |  |  |
| 4.13 | Win by making no mistakes | Avoiding blunders | Mistakes |  | Nearly circular: a mistake is defined as what loses. Control only |
| 4.14 | Stand where you cannot lose, and do not miss the moment | King safety, then taking chances offered | King safety, Chances taken |  |  |

### 5. Energy

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 5.3,5,10-11 | Engage directly, win indirectly; combine the two | A threat on one side, the blow on the other (Capablanca 22) | Two fronts |  |  |
| 5.4 | Strike weakness with strength | Undefended pieces, local majority | Loose pieces, Local majority |  |  |
| 5.13-14 | Store force, then release it at the right moment | Bring all pieces, then strike together (Capablanca 19) | Local majority, Forcing moves |  | Count men aimed at the target when the first blow lands |
| 5.17-18 (fog only) | Fake disorder, fear and weakness | Hidden defenders | Their doubt, Bait that paid |  | In ordinary chess the strength is on view |
| 5.19-20 | Sacrifice something so he snatches at it, then ambush him | Decoy sacrifice | Bait that paid |  |  |
| 5.21 | Rely on combined force, not single heroes | Pieces working together (Capablanca 19) | Mutual cover, Local majority |  |  |

### 6. Weak Points and Strong

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 6.1 | Be first on the field | Development | Development |  |  |
| 6.2 | Impose your will; do not accept his | Initiative (Capablanca 20) | Forcing moves, Safe moves | Supports |  |
| 6.3 | Draw him with gain, bar him with harm | Bait; taking squares away | Bait that paid, Safe moves | Supports |  |
| 6.4 | If he sits quietly, force him to move | No passing: players must alternate moves (FIDE 1.2-1.3) | Pass test, Forcing moves | Supports | The clearest zugzwang line in the book |
| 6.5 | Appear where he must rush to defend | Threats that force a reply | Forcing moves, Two fronts | Supports |  |
| 6.6 | March where the enemy is not | Moving through unattacked squares | Safe moves |  |  |
| 6.7 | Attack the undefended, hold the unattackable | Undefended pieces, king safety | Loose pieces, King safety |  |  |
| 6.8 (fog only) | He does not know what to defend or attack | Hidden pieces | Their doubt |  |  |
| 6.9 (fog only) | Be invisible, hold his fate | Hidden pieces | Their doubt |  |  |
| 6.10 | Advance on weak points; retreat faster than pursuit | Undefended pieces | Loose pieces |  |  |
| 6.11 | Attack what he must relieve and he has to fight | Forcing threats | Forcing moves, Two fronts | Supports |  |
| 6.13 (fog only) | See him while staying unseen | Difference in sight | Our doubt, Their doubt |  |  |
| 6.14-15 | One whole against his separate parts | Local majority | Local majority, Cut-off pieces |  |  |
| 6.16 (fog only) | Hide where you will strike, so he must guard everywhere | Hidden pieces; overworked defenders | Their doubt, Stretched defenders, Two fronts | Supports |  |
| 6.17-18 | Many possible targets make him weak everywhere | Threat held in hand (Capablanca 22); overworked defenders | Stretched defenders, Two fronts | Supports | Hiding the target adds more in fog |
| 6.19-20 (fog only) | Knowing place and time lets you concentrate | Hidden pieces | Our doubt |  |  |
| 6.22 | Keep a larger army from fighting | Pieces cut off (Capablanca 24) | Cut-off pieces | Supports |  |
| 6.23 (fog only) | Provoke him to reveal himself | Threaten, then read the reply | Our doubt |  | Tested, did not pass: replies to threats told our network less than ordinary replies |
| 6.24 | Compare armies: where is strength ample or lacking | Position evaluation | All of them together |  | The same test as 1.12-14 |
| 6.25 (fog only) | Conceal your dispositions | Hidden pieces | Their doubt |  |  |
| 6.28 | Do not repeat the winning trick | Predictability | Predictability |  |  |
| 6.30 | Avoid strength, strike weakness | Undefended pieces | Loose pieces |  |  |
| 6.31,33 | Adapt to the opponent you face | Learning an opponent's habits | Predictability |  |  |

### 7. Maneuvering

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 7.2 | Bring the army into order before manoeuvring | Development | Development |  |  |
| 7.3-4,22 | Take the long way, lure him aside, arrive first | Threaten one side, shift to the other (Capablanca 22) | Two fronts | Supports |  |
| 7.6-7 | Rushing strings out the army | Attacking before development; unsupported advances | Development, Stranded advances |  | The book also praises speed (11.19), so the two can be played against each other |
| 7.15 (fog only) | Practise deception | Hidden pieces | Their doubt |  |  |
| 7.19 (fog only) | Plans dark as night, blows like thunder | Hidden pieces | Their doubt, Unseen strike |  |  |
| 7.21 | Think before you move | Search depth | Depth |  |  |
| 7.32 | Leave a well-ordered enemy alone | Do not storm a well-guarded king | Local majority, King safety |  |  |
| 7.34-35 | Do not chase fake retreats or swallow bait | Declining a poisoned capture | Poisoned captures |  | The keen-temper and going-home parts do not fit |
| 7.36 | Leave a surrounded enemy an outlet | Stalemate is a draw (FIDE 5.2.1) | King exits, Pass test | Conflicts | Tried in fog on the king's exits: leaving one false way out scored 50.4%, no real difference |

### 8. Variation in Tactics

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 8.2 | Leave isolated positions; use cunning when hemmed in; fight when desperate | Stranded and trapped pieces; complicate when losing | Stranded advances, Cut-off pieces, Trades |  | Camping and allies do not fit |
| 8.3 | Some fights must be refused | Declining a poisoned capture | Poisoned captures |  |  |
| 8.10 | Hurt him, keep him busy, lure him | Forcing threats, bait | Forcing moves, Bait that paid | Supports |  |
| 8.11 | Rely on being ready, not on his staying away | King safety, guarded pieces | King safety, Mutual cover |  | Matters more in fog, where no check is announced |

### 9. The Army on the March

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 9.17 (fog only) | Search nearby cover for ambushers | Unseen squares that can reach our king | Scouting |  |  |
| 9.19-20 | An easy target is a bait | Declining a poisoned capture | Poisoned captures |  |  |
| 9.21 (fog only) | Read hidden movement from small signs | Guessing hidden pieces from what is visible | Our doubt |  | The principle fits, not the trees. Our network does this and scored 86% against random guessing |
| 9.31 (fog only) | If he ignores a gain, something is wrong with him | A capture not taken | Our doubt |  | In fog it can mean that he does not see it |
| 9.40 | With equal numbers, concentrate and watch | Local majority | Local majority |  |  |

### 10. Terrain

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 10.3 | Take the best open ground first | Open files and centre (Capablanca on the centre) | Key squares |  | Supply lines do not fit |
| 10.4-5 | Ground easy to leave and hard to regain | One-way moves: pawns never go back (FIDE 3.7), castling rights lost (3.8.2.1) | One-way moves |  |  |
| 10.6-7 | Neither side gains by moving first, so draw back and let him come | Mutual zugzwang; the waiting move | Pass test | Supports | Sun Tzu's army can wait. In chess someone must move |
| 10.8-9 | Hold the pass first; attack it only if weakly held | Open files and entry squares | Key squares, Local majority |  |  |
| 10.15,19 | Weak against strong ends in rout | Local majority | Local majority |  |  |
| 10.27-29 | Check three things: our readiness, his weakness, the ground | Attack readiness | Local majority, Loose pieces, King safety |  | Test all three together against each alone |
| 10.31 | Know enemy, self, heaven and earth | Studying an opponent's habits; in fog, also his hidden pieces | Predictability, Our doubt |  | Repeats 3.18 |

### 11. The Nine Situations

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 11.4 | Ground valuable to both sides | Contested key squares | Key squares |  |  |
| 11.9,45 | Hemmed-in ground, where a few can crush many | Trapped pieces | Cut-off pieces |  |  |
| 11.10 | Ground where only fighting at once saves you | Every quiet move loses | Pass test | Supports |  |
| 11.11 | Do not attack contested ground head-on | Contested key squares | Key squares |  | Only the contentious-ground clause fits |
| 11.14 | Cunning when hemmed in, fight when desperate | Complicate when losing | Trades |  |  |
| 11.15 | Split front from rear so they cannot help each other | Cut lines between pieces | Cut-off pieces, Stretched defenders | Supports |  |
| 11.18,66 | Seize what he holds dear and he will obey | Threat to queen or king | Forcing moves | Supports |  |
| 11.19 | Speed: use his unreadiness, strike unguarded spots | Development lead, undefended pieces | Development, Loose pieces, Unseen strike | Conflicts | Favours an early strike over a slow squeeze |
| 11.29 | Strike the head and the tail answers | Pieces guarding each other, recapture | Mutual cover |  |  |
| 11.37 (fog only) | Change plans so he cannot predict you | Hidden pieces, predictability | Their doubt, Predictability |  |  |
| 11.54 | Keep a strong enemy from concentrating | Cutting off pieces (Capablanca 24) | Cut-off pieces | Supports | Allies do not fit |
| 11.61 | Keep pressing the flank and you kill the commander | Lasting pressure on the king | King safety, King exits | Supports |  |
| 11.65 | If he leaves a door open, rush in | Taking the chance offered | Chances taken |  |  |
| 11.68 | Coy at first, then too fast to stop | Safety first, then forcing moves | King safety, Forcing moves | Supports | Checks the order of events, like 4.1-3 |

### 13. The Use of Spies

| Line | Idea | Chess rule or concept | Measure | Zugzwang | Note |
|---|---|---|---|---|---|
| 13.2,4,27 (fog only) | Knowledge of the enemy is worth its price | Scouting | Our doubt, Scouting |  | Measured in fog: his king's half of the board was worth about 3.5 points, its square about 10, before scouting costs |
| 13.5-6 (fog only) | Knowledge comes only from men, not from calculation | Seeing against guessing | Our doubt, Scouting |  | Our results disagree in part: calculated guesses beat random ones 86% of the time |
| 13.13 (fog only) | The spy who comes back with news | A scout that survives | Scouting |  |  |
| 13.20 (fog only) | Before striking a leader, learn who guards him | Finding the hidden king and its defenders | Our doubt, Scouting |  |  |

## Lines that don't fit

| Line | Idea | Why not |
|---|---|---|
| 1.1-2 | War is serious; study it | States importance, prescribes nothing |
| 1.3-4 | Five factors to weigh | A heading |
| 1.5-6 | People follow the ruler without fear | Pieces always obey, so there is nothing to vary |
| 1.7 | Weather and seasons | The board has no weather |
| 1.8 | What the ground is: distances, open ground, narrow passes | A definition. The advice about ground is in chapter 10 |
| 1.9 | Virtues of a commander | Character of the player, not visible in a position |
| 1.10 | Organisation, ranks, supply | No supply or chain of command |
| 1.11 | Know the five factors | A heading |
| 1.13 | Seven comparisons: rulers, generals, discipline, training, rewards | Mostly about people. Only the strength of the two sides fits, and 6.24 covers it |
| 1.15 | Keep the general who takes advice | About employment |
| 1.16-17 | Adapt the plan to circumstances | True, but too general to count |
| 1.22 | Irritate a hot-tempered enemy | FIDE 11.5 also bans annoying the opponent |
| 2.1 | The daily cost of an army | Pieces cost nothing to keep |
| 2.2-4 | Long campaigns dull the army and drain the state | Pieces do not tire. A long squeeze costs nothing by itself (conflicts zugzwang) |
| 2.7 | Know the evils of war | No rule or concept to match |
| 2.8 | Do not levy troops twice | No reinforcements |
| 2.9,15 | Live off the enemy's supplies | Captured men leave the board (FIDE 3.1.1). Would fit the trophy chess variant |
| 2.10-14 | War impoverishes the people | No rule or concept to match |
| 2.16 | Anger and rewards drive soldiers | No rule or concept to match |
| 2.17-18 | Add captured troops to your own | Captured men leave the board (FIDE 3.1.1). Would fit the trophy chess variant |
| 2.20 | The general holds the nation's fate | No rule or concept to match |
| 3.1 | Better to take the enemy whole than to destroy him | Captured or untouched, enemy men are worth nothing extra to the winner |
| 3.11 | The general is the state's bulwark | No rule or concept to match |
| 3.12-16 | A ruler who meddles ruins the army | Outside advice is banned (FIDE 11.3.1). The rules remove the problem |
| 4.4 | Knowing how to win is not winning | No rule or concept to match |
| 4.8-12 | Great victories look easy and earn no fame | About reputation |
| 4.16 | Cultivate moral law and discipline | No rule or concept to match |
| 4.17-18 | Measure, estimate, calculate, weigh, win | A list of steps. 1.12 and 6.24 carry the usable part |
| 4.19-20 | A winning army is like a flood | An image |
| 5.1-2 | Command many as you command few | No rule or concept to match |
| 5.6-9 | Notes, colours and tastes combine without end | Images |
| 5.12,22-23 | Momentum like torrents and rolling stones | Images. Pieces carry no momentum from move to move |
| 5.15 | A bent crossbow and its trigger | An image of 5.13 |
| 5.16 | Apparent chaos can be ordered | No rule or concept to match |
| 6.12 | Put him off with something odd | No chess counterpart that can be counted |
| 6.21 | The larger army of Yueh will not win by numbers | A claim about one enemy |
| 6.26-27 | Few see the strategy behind the win | No rule or concept to match |
| 6.29 | Water runs downhill | An image of 6.30 |
| 6.32 | War, like water, keeps no constant shape | An image |
| 6.34 | Seasons and elements change | No rule or concept to match |
| 7.1 | The general is commissioned | No rule or concept to match |
| 7.5 | An undisciplined army is dangerous to manoeuvre | No rule or concept to match |
| 7.8-10 | How much of the army arrives after each length of march | No marching losses on a board |
| 7.11 | An army without supplies is lost | No rule or concept to match |
| 7.12-14 | Know allies' plans, the country, local guides | Two players, and the board is known |
| 7.16 | Concentrate or divide as circumstances require | Too general to count |
| 7.17-18 | Fast as wind, still as a mountain | Images |
| 7.20 | Share the plunder | No rule or concept to match |
| 7.23-26 | Drums and banners to signal | No rule or concept to match |
| 7.27-30 | Read and use the army's mood | No morale |
| 7.31 | Rest while he toils | Pieces do not tire |
| 7.33 | Do not fight uphill | The board is flat |
| 7.37 | Closing line | No rule or concept to match |
| 8.1 | The general gathers the army | No rule or concept to match |
| 8.4-6 | Vary your tactics | Too general to count |
| 8.7-9 | Weigh gain and harm together | Too general to count |
| 8.12-14 | Five faults of a general | Traits of a person, not of a position |
| 9.1-3 | Mountains and rivers | No rule or concept to match |
| 9.4-5 | Strike when half his army has crossed | No rivers. Punishing slow development is already counted in 6.1 |
| 9.6-16 | Marshes, high ground, health of the camp | No rule or concept to match |
| 9.18 | A quiet enemy nearby trusts his position | No rule or concept to match |
| 9.22-23,25 | Birds, dust and chariots as signs | The signs themselves have no match. 9.21 carries the principle |
| 9.24,26-30 | Reading words, thirst and hunger | No rule or concept to match |
| 9.32-39 | Reading noise, anger, envoys | No rule or concept to match |
| 9.41 | Do not despise the enemy | No rule or concept to match |
| 9.42-45 | Discipline and kindness | No rule or concept to match |
| 10.1 | Six kinds of ground | A heading |
| 10.2 | What accessible ground is | A definition |
| 10.10-11 | Hold the heights | The board has no height, and 10.8 covers the idea |
| 10.12 | Do not fight far from home | No rule or concept to match |
| 10.13-14 | Six ways an army fails | A heading |
| 10.16-18 | Weak or angry officers | No rule or concept to match |
| 10.20-22 | Study these things | No rule or concept to match |
| 10.23-24 | Fight for the result, not for orders or fame | No rule or concept to match |
| 10.25-26 | Treat soldiers as sons, but firmly | No rule or concept to match |
| 10.30 | The experienced are never lost | No rule or concept to match |
| 11.1-3 | Nine kinds of ground; home and shallow ground | Rests on soldiers wanting to go home |
| 11.5-6 | Open ground and crossroads | Crossroads concern allies |
| 11.7 | What serious ground is | A definition |
| 11.8 | Hard country | No rule or concept to match |
| 11.12-13 | Allies, plunder, marching | No rule or concept to match |
| 11.16 | Keep a united enemy in disorder | No disorder on a board |
| 11.17 | Move if it helps, otherwise stand still | No passing (FIDE 1.2-1.3). Chess forbids standing still. That ban is what makes zugzwang possible (supports zugzwang) |
| 11.20-22 | Deep invasion binds the army; feed it | No rule or concept to match |
| 11.23-24,26,28 | Trapped soldiers fight hardest | Pieces have no courage. A trapped piece is only weaker (conflicts zugzwang) |
| 11.25,27 | Soldiers in danger need no orders; they are not rich | No rule or concept to match |
| 11.30 | Enemies in one boat help each other | An image of 11.29 |
| 11.31-36 | Courage, order, secrecy from your own men | No rule or concept to match |
| 11.38-44 | Burn the boats; depth binds the army | Morale |
| 11.46-50 | Orders for each kind of ground | Morale, supply and allies |
| 11.51 | The surrounded resist stubbornly | Same reason as 11.23-28 (conflicts zugzwang) |
| 11.52-53 | Allies and local guides | No rule or concept to match |
| 11.55-57 | Allies, rewards, orders | No rule or concept to match |
| 11.58-59 | Put the army in mortal danger and it survives | Same reason as 11.23-28 (conflicts zugzwang) |
| 11.60 | Go along with the enemy's purpose | No rule or concept to match |
| 11.62-64 | Cunning, sealed borders, stern councils | No rule or concept to match |
| 11.67 | Follow the rules until the decisive battle | No rule or concept to match |
| 12.1-14 | Fire, wind and water | No rule or concept to match |
| 12.15-16 | Follow through and plan ahead | Too general to count |
| 12.17,19 | Move only for advantage, otherwise stay put | No passing (FIDE 1.2-1.3). The same clash as 11.17 (supports zugzwang) |
| 12.18,20-22 | Do not fight from anger | No rule or concept to match |
| 13.1 | The cost of armies | No rule or concept to match |
| 13.3 | Who neglects this is no leader | No rule or concept to match |
| 13.7-12 | Kinds of spies | No agents or defectors |
| 13.14-19 | Paying and punishing spies | No rule or concept to match |
| 13.21-26 | Turning enemy spies; history | No rule or concept to match |

## Sources

- Sun Tzu, The Art of War, translated by Lionel Giles (1910, public domain). [Project Gutenberg 17405](https://www.gutenberg.org/ebooks/17405), the edition of 132 without the commentary, taken from the GITenberg copy on GitHub because Gutenberg's site is blocked here.
- [FIDE Laws of Chess](https://handbook.fide.com/chapter/E012023), in force from 1 January 2023. We found no reuse licence, so only article numbers and our own summaries are kept.
- J. R. Capablanca, [Chess Fundamentals](https://www.gutenberg.org/ebooks/33870) (1921), sections 19, 20, 22 and 24.
- Wikipedia: [Chess strategy](https://en.wikipedia.org/wiki/Chess_strategy), [Zugzwang](https://en.wikipedia.org/wiki/Zugzwang), [Dark chess](https://en.wikipedia.org/wiki/Dark_chess).
- C. Forsyth, [a Chess.com post](https://www.chess.com/blog/Reyth/aow) that reads Sun Tzu's five factors as chess habits, without measurements. The only earlier mapping a short search found.
- Our own fog of war and castling results, from the project's lab notebook and engine logs.
