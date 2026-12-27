# Gaps and lessons from the fog of war chess work

Chess only. Papers were read through an automatic page reader, so check the originals before quoting. "Missing" means not found in a targeted search on 22 December 2026.

## Two gaps

### 1. Outdated guesses that give no warning

When a player changes how it plays, its learned picture of the hidden board can become wrong, and nothing in its own confidence shows it.

**What we saw.** Our engine learned to castle, but its guessing network had learned from games without castling. When it was 45 to 95% sure where the enemy king stood, it was right 21% of the time. After retraining it was right 62% of the time, and the engine scored 56.4% over 4,000 fresh games (range 55.0 to 57.7).

**What has been done**

- [Off-Team Learning](https://proceedings.neurips.cc/paper_files/paper/2022/hash/631f99d8e860054410c239fc90d18270-Abstract.html) (2022) shows guesses going wrong when the way of playing changes, and trains on more varied play to reduce it. It does not measure confidence.
- [Learned Belief Search](https://arxiv.org/pdf/2106.09086v1.pdf) (2021) keeps the way of playing fixed and leaves retraining the guess for later.
- [Test-time reinforcement learning in hidden-information games](https://arxiv.org/pdf/2608.30635) (2026) warns of a “belief-strategy mismatch” and avoids it by training both together.
- [The supplement to the 2026 Stratego paper](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-026-11036-y/MediaObjects/41586_2026_11036_MOESM1_ESM.pdf) trains the guess on the final player’s games and reports no check of its confidence.
- [Deep Bayesian Policy Reuse](https://proceedings.neurips.cc/paper_files/paper/2018/file/85422afb467e9456013a2a51d4dff702-Paper.pdf) (2018) and [SafeAdapt-Poker](https://arxiv.org/html/2610.20473) (2026) do detect an opponent who changes. They watch actions and results, not guesses about hidden pieces.

Alarms of this general kind already exist outside games. [PITMonitor](https://arxiv.org/html/2603.13156) (2026) warns when a model's confidence stops matching reality, but it needs the true answer for every case. [A 2025 study](https://arxiv.org/html/2503.02552v1) uses prediction error to spot unfamiliar situations in robots.

**What is still missing.** I found no such alarm for a player's guess about hidden pieces, working only from what comes into view. That is a new use of known tools, not a new method. Fog chess gives a cheap way to build one: each time a hidden square comes into view, the engine can check what it had predicted there.

**Our first try failed.** We wrote the rules first and played 9,000 fresh games. When the old network was fairly sure of a castling enemy's king square (45 to 95%), it averaged 74% confidence and was right 23% of the time, and its own doubt never rose. Over every guess above 45% it was 83% and 48%. Our alarm caught this within 50 games in only 12% of runs, against a bar of 80%. False alarms stayed at 6 to 7% over 100 games. Shown every hidden square, the same alarm needed about 11 games. The engine rarely looked at the square it was wrong about.

**A second try worked on that failure.** We wrote the rules first again and played 26,800 fresh games. An alarm that follows the king guess alone caught the same failure within 50 games in 93% of runs, with no change to how the engine plays. The usual wait was 25 games. Letting the engine look at its favourite king square on purpose cut the wait to 17 games and cost about 0.7 points in 100 (range 2.0 lost to 0.7 gained). That passed our rule at one of three price levels, by a thin margin, so we repeated it.

**The repeat held, but the alarm is narrow.** With the alarm frozen and 18,000 new games, it caught the same failure in 85% of runs, and looking on purpose again brought the warning sooner (17 games against 29, for about 0.6 points in 100). We then tried two enemies it had never met. One castles long and one walks its king. The alarm without looking caught them within 50 games in 7% and 2% of runs, against a bar of 50%. So it repeats on the failure it was built on, and does not yet detect outdated guesses in general.

**What it still misses.** The alarm did not notice an enemy that stopped following the move 7 rule. The engine was too sure overall (said 77%, right 65%), but on the squares it could check it was about right. The squares you can check are not always the ones where you are wrong.

**The weak points.** Squares that come into view are not a random sample, so the alarm could mislead. The repair also showed no gain against Misty, so the benefit is proven only against our own engine.

### 2. How much risk to take when you can’t see everything

No setting for caution or boldness beat playing the best average move, and a better guess was worth more than any of them.

**What we saw.** Half caution scored 53% at first, then 49.3% on 4,000 fresh games. Boldness never helped, even when behind. With the fog lifted, part of the engine’s “bad luck” turned out to be the same mistake repeated.

**What has been done**

- [Parker, Nau and Subrahmanian](https://www.cs.umd.edu/~nau/papers/parker2006overconfidence.pdf) (2006) found that averaging beats assuming the worst in a chess game with hidden pieces. They tested the two extremes, not the settings in between.
- [Clark](https://arxiv.org/abs/2110.01810) (2021) found no clear effect from a caution setting in reconnaissance blind chess.
- [Risk-sensitive tree search](https://arxiv.org/pdf/2610.23565) (2026) has no opponent and no hidden information. It names partly hidden settings as future work.

**What is still missing.** A measured curve from bold to cautious under fog, split by situation, and a test that separates bad luck from repeated error.

**Can we do it?** Most of it is done. It still needs a stronger opponent than our own copies, and a full reading of the prior papers.

**The weak point.** It is mostly a negative result from a modest engine. That is honest and useful, but harder to publish alone.

## Not real gaps

Four other candidates are already taken or too small.

| Candidate | Verdict | Why |
| --- | --- | --- |
| A strong fog of war chess engine | Taken | [Obscuro](https://arxiv.org/pdf/2506.01242v2) beat the top-rated player 16 to 4 on a desktop computer. |
| Weighing guessed boards by how sensible the enemy’s moves are | Taken | Obscuro named it as future work, and [an open project](https://github.com/opowell/obscuro-chess) has built it from 246 human games. |
| Lucky results that vanish on new games | Known | [One 2026 study](https://arxiv.org/pdf/2610.09239) measured it in self-improving AI, and [another](https://neurips.cc/virtual/2026/157611) in automated research. Ours is one more example. |
| Zugzwang in fog of war chess | New but small | I found nobody measuring it, but it hardly ever came up in 21,491 enemy turns. |

We had missed that open project until this search. The engine work should compare against it.

## The record: error, fix, improvement

The gains came from sound basics, a better guess and a longer look ahead. None came from a clever plan. A score of 50% means no change. Unless Misty is named, the opponent is our own engine.

**Fixes that paid off**

| What was wrong | Fix | Gain |
| --- | --- | --- |
| The engine almost never castled | Reward early development and castling, castled by move 7 | 55% over 700 fresh games |
| We thought looking further ahead didn’t help, after only 120 games | Tested again on 600 games | 56% at two moves ahead, 60% at three |
| The guessing network had rarely seen a castled king | Retrained it on games with castling | 56.4% over 4,000 fresh games |
| The engine didn’t notice danger to its own king | Used what the enemy did *not* do: if it could have taken our king last turn, it would have | 54.1% at one move ahead, 53.5% at three |

None of these four is proven against Misty. Three scored higher there, but the ranges still include zero gain. The retrained network scored no better at all.

**First results that turned out to be luck**

| Idea | First look | On fresh games |
| --- | --- | --- |
| Half caution | 53% | 49.3% |
| Guard pieces that are attacked more than defended | 56% | 51.2% |
| Study Misty’s own games | +11 points | 0 on new games, +8 pooled (range -2 to +18) |
| More guessed boards to protect the queen | 53.7% | 51.4% (range 49.4 to 53.4) |

**Mistakes along the way**

- **Missed Misty.** The first search for existing engines checked one site and stopped. Misty turned up later and became the main sparring partner.
- **Got the style wrong.** The first version was built to sacrifice and strike. The plan had been zugzwang first, so it was rebuilt.
- **Pointed at the wrong square.** A clue about the hidden king pointed to where it had just left. A control run caught it, and the earlier numbers were thrown out.
- **Doubled an effect by accident.** One Art of War pattern went to the sealed games when it should not have. That sealed set is used up and can’t be replaced.
- **Called draws too early.** The referee code ended 88 Stockfish games one move too soon. They were resumed and finished.
- **Was too hopeful.** The AI wrote odds for 12 chess ideas before testing them, averaging 43%. None of the 12 passed. A thirteenth, given 20%, then passed narrowly (looking at the king square on purpose). Ideas that did work had no odds written down, so this is a warning sign and not a fair score.

**What we do differently now**

1. Write the pass rule before the test.
2. Treat a first win as a lead, and count it only on fresh games.
3. Retrain the guess whenever the engine’s play changes.
4. Add a control where the answer is already known.
5. Search the whole web for existing work before building.
