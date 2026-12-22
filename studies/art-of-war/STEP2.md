> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited. Sealed data files are not included; their checksums are. Rules, numbers and verdicts are unchanged.

# Step 2: which lines go with winning? Rules written before any real result was looked at

Written 2026-12-22. Nothing below has been run on real results. The method has only been tried on real positions with invented results. (True when written. Results are at the end.)

## Question
At the same Stockfish score, material, ratings and clock, does a Sun Tzu counter still tell us who wins? Ordinary games answer it for human players: a pass means "easier to win for people", not "objectively better". Fog games between two equal copies of our engine answer it for fog.

## Data
| Set | Games | Use |
|---|---|---|
| `practice/lichess_2025-08.parquet` | 80,000 rated games with Stockfish scores, August 2025 | Practice |
| `sealed/lichess_2025-09_DO_NOT_OPEN.parquet` | 60,000, September 2025 | Opened once |
| `practice/fog_practice.npz` | 3,000 fog self-play games, seed 830,000,000 | Practice |
| `sealed/fog_sealed_DO_NOT_OPEN.npz` | 3,000, seed 840,000,000 | Opened once |

No castling-study games are in either Lichess set (that study used months up to July 2025). Seeds 820,000,000 to 849,999,999 belong to this study. "Sealed" means nobody has looked: the script that made each file printed only its size and checksum. Checksums are at the end.

## Counters
23 on ordinary games and 29 on fog games (`counters.py`, `snap.py`, `fog_snap.py`), White minus Black, after moves 12 and 20, from moves already played only. The three hindsight measures that can be used (bait paid, poisoned captures, chances taken) count only what was settled before that moment. Not included: the pass test, time to convert, predictability, depth and mistakes.

Local majority is counted twice: around the enemy king, and at the square where each new fight starts.

A counter that is zero in more than 95% of positions is reported as "can't tell". On the fog practice set that already rules out "king hidden", because both kings are nearly always hidden. Attacks near our king are part of what is known in fog, so 27 fog counters are left to judge.

## Pass rule
1. **Practice.** Add one counter at a time to what is already known (score, rating, material, clock). Known for fog: material, mobility, attacks near the king, playing style. A counter passes if all four hold:
   - it improves the forecast on games left out of the fit, with an interval above zero after allowing for the number of counters tried;
   - it points the same way at moves 12 and 20;
   - it points the way Sun Tzu says (written in `SIGN` in `learn.py`);
   - one ordinary step of it (one standard deviation) is worth at least 0.5 points per 100 games.
2. **On its own feet.** Each counter that passed must pass again with the others known, so a stand-in is not credited.
3. **Sealed.** At most the 8 best go on. Coefficients are fixed from practice games. The sealed set is scored once, 95% intervals corrected for the number carried (Holm).
4. A clear result in the wrong direction is reported as "against Sun Tzu".
5. **Sun Tzu's ranking (3.3).** Predicted order of gain: safe moves, cut-off pieces, trades, then men around the enemy king. It holds only if the order matches on practice and on sealed games.
6. **The squeeze.** Safe moves and king exits are reported whatever they show.

Going with winning isn't causing it. The best few then go to the engine study to try as rewards against the plain engine, under that study's own rules.

## Checks done
- 39 hand-worked answers (`test_counters.py`). One of my own answers was wrong and is marked.
- Exchange arithmetic: 10,514 moves against brute force, 0 differ.
- Fog sight: 6,000 views against our engine. 25 differed, all because the test had not been told the last double pawn step; all 25 match once it is.
- Swapping colours flips every counter: 36,800 values, 0 fail.
- Invented results with nothing planted (20 runs on 12,000 games, 23 counters): no false pass.
- Invented results with three effects of about 1.5 points planted (9 runs on 12,000 games): men around the king passed both steps 9 times, safe moves 8, two fronts 5. Unplanted stand-ins that passed step 1 were all dropped in step 2.
- Full practice set, 80,000 games: 3 runs with nothing planted gave no false pass. With effects of about 0.5 points planted, safe moves and men around the king passed 3 times out of 3, two fronts never. So 0.5 points is about the smallest effect we can see.
- Fog, 3,000 games: 10 runs with nothing planted gave no false pass. With effects of about 2.8 points planted, men around the king and two fronts each passed 9 times out of 10. **Safe moves never passed**, because it nearly repeats mobility, which the engine's score already contains. In fog, this method can't credit or reject safe moves. Smaller fog effects can also be missed.

## If Marko moves a label
Edit `map.txt`, then run `build.py giles_lines.csv` and `write_md.py`. A line moved to "doesn't fit" doesn't change the counters. Remove a counter from the study by deleting it from `SIGN`, before the real run.

## Order of work once Marko says go
`snap.py` and `fog_snap.py` on the practice sets, `learn.py real`, report, then the sealed sets once.

## Checksums (sha256)
- 2f1b7cdeb21d4ea9de40bd33386ed0ef64849b2f99bb75ef72196e00b8ce1000  practice/lichess_2025-08.parquet
- a973c7095bf76447ee9cd25074f953793f77600d326b21973e21606d767ef3a2  practice/fog_practice.npz
- bb40479aef04cfad4292fab1522d1f807c21ed80ef5aae673a9abcb8450d578a  sealed/lichess_2025-09_DO_NOT_OPEN.parquet
- 3b998be2c23ea841f32fe81128a08d7eb333b42bf227e7ec887ae5075aa2f642  sealed/fog_sealed_DO_NOT_OPEN.npz
- 9babc7df857ba952476088f170c8f5569288c8e3806177c8ef82e9dd38b60579  engine/fog.cpp used for the fog games
- d68f065a1a506f53a938a4264a262477080ded05cf1f04268162fa341dfec531  engine/nets/net1.npz used for the fog games

## Changes made after the stress check, before the real run (2026-12-22)
- King exits is a two-way test (see STRESS.md).
- The sealed scoring is now written (`learn.py sealed`): score bands, scaling and weights come from practice games only. A counter is confirmed if its Holm-corrected interval is above zero and its direction on the sealed games matches practice at both moments. Tried on invented results: a planted effect was confirmed, two unplanted counters were not.
- Marko handed the labels over on 2026-12-22: "stress it and if it checks out just see how you can use it".

## Practice result, and what goes to the sealed games (written before opening them, 2026-12-22)
- Ordinary, 80,000 games. Passed step 1: development, centre control, cut-off pieces, safe moves. On its own feet: development only. The other three carry much the same information.
- Fog, 3,000 games. Passed both steps: loose pieces, our doubt about hidden men.
- Sun Tzu's ranking (3.3) failed on practice. Gains: safe moves 0.25, cut-off 0.27, trades 0.01, men around the king 0.04 bits per 1000 games. The first two swap places and so do the last two, too close to call.
- To confirm on sealed games: development (ordinary); loose pieces and our doubt (fog).
- Reported only, never called confirmed: safe moves and king exits (point 6 of the rule), and centre control and cut-off pieces, to see whether the group repeats.

## Correction, found after the sealed games were opened (2026-12-22)
The printed effect size added moves 12 and 20 together instead of averaging them, so the 0.5-point floor was really 0.25. The gains and intervals were not affected. With the floor applied properly to the practice games:
- Ordinary step 1: development (0.56), cut-off pieces (0.66) and safe moves (0.60) pass. Centre control (0.48) does not.
- Ordinary step 2: **nothing passes.** Development still improves the forecast with the others known (0.22 bits, 0.07 to 0.36), but its own share is 0.43 points.
- Fog: unchanged. Loose pieces (2.4) and our doubt (2.5) pass both steps.
So development should not have gone to the sealed games. Its result there is real, but it does not count as a pass under the rule. The ordinary sealed set is now used up. The ranking test (3.3) uses gains, so its failure stands.
The checks with invented results were run again with the fix: the 0.5-point plant is right at the floor, so step 2 now drops some true effects of that size (men around the king 3 of 3 times, safe moves 1 of 3). The larger plants pass as before. Old outputs are kept as `*_doubled_effect.txt`.

## Sealed result (opened once)
| Counter | Gain, bits per 1000 games | Points per 100 games per step, move 12 / move 20 | Verdict |
|---|---|---|---|
| Fog: loose pieces | 6.92 (2.73 to 11.10) | -2.3 / -2.6 | Confirmed |
| Fog: our doubt about hidden men | 4.55 (0.64 to 8.45) | -1.7 / -2.2 | Confirmed |
| Ordinary: development | 0.52 (0.30 to 0.75) | +0.8 / +0.4 | Repeats, but failed the rule on practice |
| Ordinary: centre control | 0.29 (0.06 to 0.53) | +0.6 / +0.3 | Reported only |
| Ordinary: safe moves | 0.23 (0.01 to 0.44) | +0.4 / +0.7 | Reported only |
| Ordinary: cut-off pieces | 0.15 (-0.03 to 0.34) | -0.7 / -0.5 | Reported only |
| Ordinary: king exits | 0.03 (-0.07 to 0.12) | -0.1 / +0.3 | Nothing, either way |

The fog comparison knows material, mobility, attacks near the king and playing style, not the engine's full search. Loose pieces may partly be tactics the engine would find by looking ahead. All players are equal copies of our engine from before the retrained network.

## Engine follow-up (2026-12-22, E23 in studies/engine/PLAN.md)
Counting loose pieces for both sides on the guessed boards. It did not pass: 51.2% over 1,000 games one move ahead (97.5% interval 47.9 to 54.3) and 48.7% over 600 games three moves ahead (44.8 to 52.6). The pattern goes with losing, but rewarding it adds nothing measurable.
