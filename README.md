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

**A chess engine that can't see the whole board, and a game you can play against it.**

In fog of war chess you see only the squares your pieces can reach. You win by taking the king. The engine plays under the same fog, so it has to guess what is hidden and act on the guess.

![A real game: on the left what the engine sees, on the right the real board](assets/game.gif)

*A real game against the first version, won in seven moves. Red marks where the engine thinks the enemy king is. When the king castles out of sight, the engine stays sure of the old square until a line opens and it sees the king.*

## Play it

**[Play in your browser](https://asauluk.github.io/sakma-engine/)**. Nothing to install. It works on a phone too.

To run your own copy, download the repository and open `docs/index.html`, or use a terminal with Python 3:

```
git clone https://github.com/asauluk/sakma-engine.git
python3 sakma-engine/play.py
```

After the game you can lift the fog and see what each side missed.

## What it builds on

In 2003 a group of Australian defence researchers (Smet, Calbert, Scholz and others) used chess to ask what matters more: material, tempo or thinking further ahead. In [2005](https://www.mssanz.org.au/modsim05/papers/scholz.pdf) (Scholz, Hengst, Calbert and others) they went on to hidden pieces and machine learning.

I checked one of their numbers first. They report that looking one move deeper scores 85 to 98%. My engine got 82 to 88%.

Then I asked what seeing is worth. In my engine's games, seeing about 5% more of the hidden squares makes up for a missing knight, 9% for a rook and 17% for a queen. ([Details](research/log/004-how-much-sight-makes-up-for-a-missing-piece.md))

## How it works

1. **Guess.** A network trained on the engine's games against itself estimates where the hidden pieces are.
2. **Imagine.** The engine fills in the fog many times, each time with a different likely board.
3. **Choose.** It looks up to three moves ahead on those boards and picks the move that does best on average. A second network, trained on about 1 million positions scored by [Stockfish](https://github.com/official-stockfish/Stockfish), helps it judge them.

## The problem

Most real decisions are made on a partial, slightly outdated picture. Whoever acts on it has to judge three things: what is probably out there, how sure they are, and how much risk to take. I wanted to test that where the answer can be checked. In fog chess, the fog lifts after the game and shows who was right.

## Choices I made

- **Fog of war chess instead of ordinary chess,** because the truth is hidden during play and available afterwards.
- **Some games are locked away.** No version trains on them, so the final test stays fair.
- **An outside opponent.** The engine is measured against [Misty](https://github.com/brianhliou/misty) by Brian Liou, not only against copies of itself.
- **Risk is a separate question** from scouting, guessing and position.

## What worked

If the enemy could have taken our king last turn, it would have. So any threat to the king now must come from its last move. The engine uses that to sense danger.

It scored 54.1% over 1,000 new games against the same engine without it, and 53.5% when both looked three moves ahead. The gain is small, but it held on new games. Against Misty it is not proven. ([Details](research/log/018-can-the-engine-sense-danger-to-its-king.md))

## What didn't

My idea was that the right amount of risk depends on the situation. Caution, boldness and switching between them were tested in a study of about 80,000 games. Nothing beat playing the best average.

What helped was fixing the engine's outdated picture of its opponent: 56.4% over 4,000 new games. **Better information came before any attitude to risk.** ([Risk](research/log/016-how-much-risk-should-a-fog-chess-engine-take.md), [the outdated picture](research/log/017-the-networks-picture-of-the-opponent-was-out-of.md))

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
