# Experiment log

Built by `python research/lab.py index`. Edit the files in `log/`, not this one.

| No. | Date | Question | Verdict | In short |
|---|---|---|---|---|
| 001 | 2026-12-21 | [Does learning where hidden pieces are help?](log/001-does-learning-where-hidden-pieces-are-help.md) | passed | 86% against the same engine guessing at random |
| 002 | 2026-12-21 | [Does knowing an opponent's habits help?](log/002-does-knowing-an-opponents-habits-help.md) | mixed | +7 points, then -8 when the opponent switches |
| 003 | 2026-12-21 | [Can the engine win by squeezing the opponent into zugzwang?](log/003-can-the-engine-win-by-squeezing-the-opponent-into.md) | failed | It squeezed more and finished less |
| 004 | 2026-12-21 | [How much sight makes up for a missing piece?](log/004-how-much-sight-makes-up-for-a-missing-piece.md) | passed | Safe moves predict the winner beyond material |
| 005 | 2026-12-21 | [Does developing and castling early help?](log/005-does-developing-and-castling-early-help.md) | passed | 55% in self-play, not confirmed against Misty |
| 006 | 2026-12-21 | [Does studying Misty's games help against Misty?](log/006-does-studying-mistys-games-help-against-misty.md) | failed | +11 points at first, 0 on new games |
| 007 | 2026-12-21 | [Does a threat make the enemy reveal its king?](log/007-does-a-threat-make-the-enemy-reveal-its-king.md) | failed | Replies to threats told us less, not more |
| 008 | 2026-12-21 | [Does training on fog first make a better normal chess engine?](log/008-does-training-on-fog-first-make-a-better-normal.md) | failed | 48 to 50%, no gain |
| 009 | 2026-12-22 | [Should the trap leave one false way out?](log/009-should-the-trap-leave-one-false-way-out.md) | failed | 50.4%, no difference |
| 010 | 2026-12-22 | [How often does true zugzwang appear?](log/010-how-often-does-true-zugzwang-appear.md) | described | Almost never in our games |
| 011 | 2026-12-22 | [All aims at once, or one at a time?](log/011-all-aims-at-once-or-one-at-a-time.md) | mixed | One at a time beats all at once, not the plain engine |
| 012 | 2026-12-22 | [Does looking further ahead help in fog?](log/012-does-looking-further-ahead-help-in-fog.md) | passed | Three moves ahead beats one, 60% |
| 013 | 2026-12-22 | [Is hiding our own king worth it?](log/013-is-hiding-our-own-king-worth-it.md) | failed | Knowing about the attack was the whole gain |
| 014 | 2026-12-22 | [Can a hidden queen be spotted from its owner's moves?](log/014-can-a-hidden-queen-be-spotted-from-its-owners.md) | passed | Right 51% of the time, against 24% from position |
| 015 | 2026-12-22 | [Can the enemy's moves reveal its hidden king in fog?](log/015-can-the-enemys-moves-reveal-its-hidden-king-in-fog.md) | failed | Real but useless, and worse against Misty |
| 016 | 2026-12-22 | [How much risk should a fog chess engine take?](log/016-how-much-risk-should-a-fog-chess-engine-take.md) | failed | No setting beat playing the best average |
| 017 | 2026-12-22 | [The network's picture of the opponent was out of date](log/017-the-networks-picture-of-the-opponent-was-out-of.md) | passed | Fixing the guess: 56%, more than any risk setting |
| 018 | 2026-12-22 | [Can the engine sense danger to its king?](log/018-can-the-engine-sense-danger-to-its-king.md) | passed | 54% in self-play, not proven against Misty |
| 019 | 2026-12-22 | [Is bad luck really luck?](log/019-is-bad-luck-really-luck.md) | described | Part of it is the same mistake repeated |
| 020 | 2026-12-22 | [Does scouting for its own sake pay?](log/020-does-scouting-for-its-own-sake-pay.md) | failed | 49.7% for the best of six rules |
| 021 | 2026-12-22 | [Can the engine learn where it is too hopeful?](log/021-can-the-engine-learn-where-it-is-too-hopeful.md) | failed | 48%, no gain |
| 022 | 2026-12-22 | [Does the risk result hold three moves ahead?](log/022-does-the-risk-result-hold-three-moves-ahead.md) | failed | Nothing beat the average there either |
| 023 | 2026-12-22 | [Can a repeated blind spot be used as information?](log/023-can-a-repeated-blind-spot-be-used-as-information.md) | failed | 51.4% in games, not proven |
| 024 | 2026-12-22 | [When is it ideal to castle?](log/024-when-is-it-ideal-to-castle.md) | mixed | No cliff at move 7; king safety pays in fog |
| 025 | 2026-12-22 | [Does the Art of War say anything a chess game can test?](log/025-does-the-art-of-war-say-anything-a-chess-game-can.md) | mixed | Two fog patterns held on sealed games |
| 026 | 2026-12-22 | [Does guarding attacked men help?](log/026-does-guarding-attacked-men-help.md) | failed | 56% in development, 51% and 49% on fresh games |
| 027 | 2026-12-22 | [Sniper pawn and trophy chess](log/027-sniper-pawn-and-trophy-chess.md) | mixed | A rook that can be sniped plays like a minor piece |
| 028 | 2026-12-22 | [How does it do against Stockfish?](log/028-how-does-it-do-against-stockfish.md) | mixed | It works. Stockfish still wins |
| 029 | 2026-12-22 | [Danger to every piece, or simply more guesses?](log/029-danger-to-every-piece-or-simply-more-guesses.md) | passed | 52.3% and 52.0%, both by a thin margin |
| 030 | 2026-12-22 | [Can an alarm tell when the guess is out of date?](log/030-can-an-alarm-tell-when-the-guess-is-out-of-date.md) | failed | Caught the known failure in 12% of runs, needed 80% |
| 031 | 2026-12-22 | [Does following the king guess alone make a better alarm?](log/031-does-following-the-king-guess-alone-make-a-better.md) | mixed | 93% on the failure it was built on, 85% in the repeat (032) |
| 032 | 2026-12-22 | [Does the king guess alarm hold up on new games?](log/032-does-the-king-guess-alarm-hold-up-on-new-games.md) | mixed | Repeats on the failure it was built on, does not carry over to new ones |
| 033 | 2026-12-22 | [Can the engine learn to judge positions from Stockfish?](log/033-can-the-engine-learn-to-judge-positions-from.md) | passed | 56% three moves ahead, now part of the engine |
| 034 | 2026-12-22 | [How strong is each version?](log/034-how-strong-is-each-version.md) | described | About level with a time-limited Misty in fog |
| 035 | 2026-12-27 | [Does a large language model notice when its picture is out of date?](log/035-does-a-large-language-model-notice-when-its.md) | failed | No. The opponent changed a habit, accuracy fell from 70% to 20%, stated confidence stayed at 67 to 68% |
