# The studies

| Folder | Question | Read first |
|---|---|---|
| `engine/` | What makes a fog chess engine play better? | `PLAN.md`: every pass rule and result |
| `risk/` | How much risk should it take? | `RESULTS.md`, then `PLAN.md` and `PRIOR_WORK.md` |
| `stale-alarm/` | Can the engine tell when its guesses are out of date? | `RESULTS.md`, `look/RESULTS.md`, then `repeat/RESULTS.md` |
| `language-model/` | Does a large language model notice when its picture is out of date? | `RESULTS.md`, then `PLAN.md` |
| `castling/` | When should you castle? | `CASTLING.md` |
| `art-of-war/` | Which of Sun Tzu's ideas can a chess game test? | `CROSSWALK.md`, then `STEP2.md` |

**About the scripts.** They are working research scripts, kept close to how they ran, so they are terse and write to `/tmp`. Some need data made by an earlier script. Some, such as `castling/patch_engine.py`, were written for an earlier version of the engine and won't run on the current one. The engine in `engine/` and the match in `examples/` are the parts meant for reuse.

From a study folder, run a script with the engine on the path:

```
cd research/studies/engine
PYTHONPATH=../../../engine python depth.py
```

`studies/risk/` and `studies/stale-alarm/` have their own copies of the engine, because each study fixed the version it tested.

**Rule check.** `engine/tests/test_rules.py` compares our rules with OpenSpiel over 400 random games (46,078 positions). Two differences show up, both known. We stop 12 games earlier as draws. In 38 positions right after a double pawn step, OpenSpiel shows a player the en passant square as visible and we don't.

**Games.** `engine/games/` holds every saved game against Misty and Stockfish, one JSON record per line. Files named `e24` and `e25` are Stockfish, `ladder` is our own versions, `rate_normal` is against the Maia bots, the rest Misty.

**Not included.** Sealed test games, one test that used a person's private games, networks trained for single tests, and downloads you can get at the source: Lichess games and puzzles, and the Giles translation of Sun Tzu. Links are in `CREDITS.md`.

Scripts that import `chess` (python-chess) or `fow_chess` (Misty) use GPL-3.0 software that you install separately.
