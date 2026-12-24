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

An open notebook on one question: **how should a machine decide when it can't see the whole board?**

In fog of war chess you see only the squares your pieces can move to, and you win by taking the king. We built a small engine that guesses what it can't see, then ran experiments on it. Every experiment is logged here, including the ones that failed.

This is independent work. There is no paper, no university behind it, and no machine learning breakthrough.

## Where this started

Sakma began as a way to study the battlefield in Russia's war against Ukraine: how to reason when the picture is late and incomplete. Chess became the test bench, because in chess we can lift the fog and check who was right.

The map research lives in a separate private repository, `sakma-maps`, and its methods stay closed on purpose. This engine is not trained on battlefield data.

## What we have found so far

1. **Better information helped where no attitude to risk did.** We tried caution, boldness and switching between them, in a study of about 80,000 games. Nothing beat playing the best average. Repairing the engine's picture of the hidden pieces scored 56.4% over 4,000 fresh games. ([016](log/016-how-much-risk-should-a-fog-chess-engine-take.md), [017](log/017-the-networks-picture-of-the-opponent-was-out-of.md))
2. **A model goes out of date when behaviour changes, and doesn't notice.** We taught the engine to castle early. Its picture of the opponent still came from games without castling. When it was fairly sure where the king was, it was right 21% of the time. After retraining, 62%. We built an alarm for it. It repeats on the failure it was built on (85% of runs) and does not carry over to new ones (7% and 2%). ([017](log/017-the-networks-picture-of-the-opponent-was-out-of.md), [030](log/030-can-an-alarm-tell-when-the-guess-is-out-of-date.md), [031](log/031-does-following-the-king-guess-alone-make-a-better.md), [032](log/032-does-the-king-guess-alarm-hold-up-on-new-games.md))
3. **What the opponent did not do is evidence.** If the enemy could have taken our king last turn, it would have. Using that to sense new danger scored 54.1% over 1,000 fresh games. ([018](log/018-can-the-engine-sense-danger-to-its-king.md))
4. **First-round winners are often luck.** Several ideas looked good in a first round and vanished on fresh games. ([006](log/006-does-studying-mistys-games-help-against-misty.md), [016](log/016-how-much-risk-should-a-fog-chess-engine-take.md), [022](log/022-does-the-risk-result-hold-three-moves-ahead.md), [026](log/026-does-guarding-attacked-men-help.md))

All of these come from the engine playing copies of itself. **None is proven against another engine.**

## How strong is it?

| Opponent | Result |
|---|---|
| Stockfish 16, normal chess, limited strength | Breaks even near 1750 on Stockfish's own scale. Not a Chess.com rating |
| Stockfish 16, normal chess, full strength | Lost 40 of 40 |
| Stockfish 16 in fog, using our guesses, equal time | We score 36.5% of 200 games |
| Misty, open-source fog engine | 47% over 115 games, with Misty held to our time and memory limits, which may weaken it |

## Try it

**Play it:** download the repository and open `web/index.html` in a browser. Nothing to install.

**Run a match** (needs Python with numpy, and a C++ compiler):

```
pip install numpy
python examples/quick_match.py
```

## Add an experiment

```
python lab.py new "Does scouting early help?"
```

This creates a numbered file in `log/` from the template. Write the pass rule before you run anything, then fill in the result and set `verdict` and `short`. Then:

```
python lab.py index     # rebuilds LOG.md
python lab.py check     # looks for files that should stay private
git add -A && git commit -m "Log experiment 033" && git push
```

## How we work

- The pass rule is written before the run, and guesses are written down too.
- A first-round winner is only a lead. It has to win again on fresh games.
- Some games are sealed and opened once.
- Failures and our own errors stay in the log.

Marko Asauľuk sets the questions and picks the direction. Claude, Anthropic's AI model, writes the code, runs the experiments and drafts the write-ups. The loop, where a person directs, a machine tests and the result changes the next question, is a form of augmented intelligence. It owes something to [AI² by MIT and PatternEx (2016)](https://news.mit.edu/2016/ai-system-predicts-85-percent-cyber-attacks-using-input-human-experts-0418), which paired machine detection with "analyst intuition" in cybersecurity.

## What is where

| Folder | What it holds |
|---|---|
| [LOG.md](LOG.md), `log/` | Every experiment, one file each |
| `engine/` | Rules, search and the hidden-piece network. `net2` is the current network |
| [GAPS.md](GAPS.md) | What seems to be missing in the field, and our record of errors and fixes |
| `web/` | The playable version |
| `examples/` | A two-minute match to run |
| `studies/` | Full plans, scripts and raw results behind the log. [Start here](studies/README.md) |
| [CREDITS.md](CREDITS.md) | The work this builds on |

## Licence

[MIT](LICENSE). Reuse it as long as you keep the copyright notice. Some scripts import python-chess or Misty, which are GPL-3.0 and installed separately. The logo is the project's identity and is not covered by the MIT licence.
