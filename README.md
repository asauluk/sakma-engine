<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo.svg" alt="Project Sakma" width="220">
</picture>

# sakma-engine

> **sakma** (сакма) *noun, historical*
> 1. The track left on the steppe by passing riders.
> 2. That track as evidence: frontier scouts read it to judge how many had passed, and which way they went.
>
> *Origin: probably Turkic.*

**How much is information worth, and when does being confident in it become a liability?**

I use fog of war chess as a lab for that question. You see only the squares your pieces can reach, and you win by taking the king. My engine plays under the same fog, so it has to guess what is hidden and act on the guess. After each game I can check what it believed against what was true.

Chess is the lab, not the subject. Large AI models never have all the information either, and people act on their answers. I want to know what it takes to get sound analysis from a system that can't see everything. So far I have tested this on a small engine, where a wrong belief can be measured, and once on a large model.

![A real game: on the left what the engine sees, on the right the real board](assets/game.gif)

*A real game against the first version, won in seven moves. Red marks where the engine thinks the enemy king is. When the king castles out of sight, the engine stays sure of the old square until a line opens and it sees the king.*

**Current strength, normal chess:** about 1826 on the Lichess blitz scale when it looks five moves ahead (95% range 1784 to 1882), and about 1605 when it looks three moves ahead (1570 to 1644). These are my estimates from 300 games each against open-source Maia bots, played on 2026-12-22, with the bots' Lichess ratings read on 2026-12-24. A second opinion from Stockfish 16 at limited strength puts the five-move version at about 1745 (1719 to 1771, 800 games), measured before the judge network was added. These are not a rating on Lichess or Chess.com. Fog of war has its own ladder, where the first version is 1000 and the current one 1175, and that scale cannot be compared with these. [How it is measured](research/log/034-how-strong-is-each-version.md)

## Play it

**[Play in your browser](https://asauluk.github.io/sakma-engine/)**. Nothing to install. It works on a phone too.

To run your own copy, download the repository and open `docs/index.html`, or use a terminal with Python 3:

```
git clone https://github.com/asauluk/sakma-engine.git
python3 sakma-engine/play.py
```

After the game you can lift the fog and see what each side missed.

## What I found

### 1. The engine was confidently wrong and didn't know it

When its opponents started castling early, the engine's picture of them went out of date. When it was fairly sure where the enemy king was (45 to 95%), it averaged 74% confidence and was right 23% of the time. Its own confidence never showed a problem. ([Details](research/log/030-can-an-alarm-tell-when-the-guess-is-out-of-date.md))

Training it again on current games helped: the updated engine scored 56.4% against the old one over 4,000 new games. Against Misty, an outside engine, it showed no gain. ([Details](research/log/017-the-networks-picture-of-the-opponent-was-out-of.md))

The engine never flagged the problem. It came out of a separate study of recorded games, so I tried to build an alarm that would flag it. On new games it caught the failure it was built for in 85% of runs. Against two kinds of opponent it had never met, it caught 7% and 2%. **How a system can tell that its picture is out of date, in a case nobody prepared it for, is still open.** ([Details](research/log/032-does-the-king-guess-alarm-hold-up-on-new-games.md))

One small test on a large model so far: when the opponent changed a habit, Claude Opus 5.6 stayed just as confident (67%, then 68%) and went from 70% right to 20%. Telling it that its information might be out of date lowered its confidence a little but never changed its answer. This was one model, one kind of change and 30 positions per condition, and Claude also wrote the test. ([Details](research/log/035-does-a-large-language-model-notice-when-its.md))

### 2. Seeing a little more can be worth a piece

This part builds on work by Australian defence researchers. In 2003 a group of them (Smet, Calbert, Scholz and others) used chess to ask what matters more: material, tempo or thinking further ahead. In [2005](https://www.mssanz.org.au/modsim05/papers/scholz.pdf) (Scholz, Hengst, Calbert and others) they went on to hidden pieces and machine learning.

I started with one of their numbers. They report an advantage of 85 to 98% from looking one move deeper. In my own set-up the deeper side scored 82 to 88% of the points, counting a draw as half, which is close. I have read only the abstract of the 2003 paper, so my set-up may differ from theirs and this is not a replication.

Then I asked what seeing is worth. In my engine's games, seeing about 5% of the hidden squares makes up for a missing knight, 9% for a rook and 17% for a queen. These numbers belong to this engine and these games. I haven't checked them with another engine. ([Details](research/log/004-how-much-sight-makes-up-for-a-missing-piece.md))

### 3. Better information helped more than any attitude to risk

My idea was that the right amount of risk depends on the situation. I tested caution, boldness and switching between them in a study of about 80,000 games. Nothing beat playing the best average. Fixing the outdated picture did. ([Details](research/log/016-how-much-risk-should-a-fog-chess-engine-take.md))

### 4. Silence is information too

If the enemy could have taken the engine's king last turn, it would have. So any threat to the king now must come from the enemy's last move. The engine uses that to sense danger. It scored 54.1% over 1,000 new games against the same engine without it. The gain is small, and against Misty it is not proven. ([Details](research/log/018-can-the-engine-sense-danger-to-its-king.md))

## What comes next

- Measure how often each version is confident and wrong, next to how strong it is.
- Train against varied opponents and test on styles the engine has never seen. The goal is that it starts to doubt when things change.
- Measure what seeing is worth again, at another search depth and against an outside engine.

## How it works

1. **Guess.** A network trained on the engine's games against itself estimates where the hidden pieces are.
2. **Imagine.** The engine fills in the fog many times, each time with a different likely board.
3. **Choose.** It looks up to three moves ahead on those boards and picks the move that does best on average. A second network, trained on about 1 million positions scored by [Stockfish](https://github.com/official-stockfish/Stockfish), helps it judge them.

## Choices I made

- **Fog of war chess instead of ordinary chess,** because the truth is hidden during play and available afterwards.
- **Some games are locked away.** No version trains on them, so the final test stays fair.
- **An outside opponent.** The engine is measured against [Misty](https://github.com/brianhliou/misty) by Brian Liou, not only against copies of itself.
- **Risk is a separate question** from scouting, guessing and position.

## How strong is it?

| Opponent | Result |
|---|---|
| Misty, in fog | 51% over 120 games, about level, but with Misty held to a short time and less memory. At its normal settings I expect Misty to be stronger |
| Stockfish 16, in fog, using this engine's guesses | 49% over 200 games |
| Stockfish 16 at full strength, normal chess | An earlier version lost 40 of 40 |

In normal chess, at the strength of the playable page, it is about 1600 on the Lichess blitz scale by my estimate, and about 1800 when it looks five moves ahead instead of three. That comes from games against the Maia bots. The engine has never played on Lichess, and this is not a Chess.com rating. [How it is measured](research/log/034-how-strong-is-each-version.md)

## How it was made

AI wrote the code and ran the experiments under my direction. The way of working is augmented intelligence, inspired by [AI² from MIT and PatternEx (2016)](https://news.mit.edu/2016/ai-system-predicts-85-percent-cyber-attacks-using-input-human-experts-0418). This is independent work, with no university or published paper behind it.

## Where this started

Sakma began as a way to study the battlefield in Russia's war against Ukraine: how to reason when the picture is late and incomplete. The map research lives in a separate private repository, `sakma-maps`, and its methods stay closed on purpose. This engine is not trained on battlefield data.

## What is inside

| Folder | What it holds |
|---|---|
| `docs/` | The playable page |
| `engine/` | The engine in C++, its trained networks and a Python wrapper |
| `examples/` | A short match between two versions, to run yourself |
| [`research/`](research/README.md) | Every experiment, including the failures |
| [CREDITS.md](CREDITS.md) | The work this builds on |

## Licence

[MIT](LICENSE), © 2026 Marko Asauľuk. Some research scripts use python-chess or Misty, which are GPL-3.0 and installed separately. The logo is the project's identity and is not covered by the MIT licence.
