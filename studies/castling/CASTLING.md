# When to castle

**Short answer:** castle as soon as it is the best quiet move, usually moves 6 to 10. Move 7 is a fair target, not a cliff. In fog, value castling highly but don't force it by a fixed move.

## 1. Human games (327,150 Lichess rated games with Stockfish evaluations)

Slices from eight months, March 2023 to July 2025, with at least three minutes a side. Positions were matched on Stockfish evaluation (half-pawn steps), rating band, move number, side and what the opponent had done. Results are adjusted for the rating gap.

| Question | Result |
|---|---|
| Castle now or make another move? | Castling now scored 1.0 more points per 100 games |
| The same, when both moves were sound (Stockfish loss of 0.2 or less) | No difference: -0.1, range -0.3 to +0.2 |

So castling gains mostly because the moves people play instead are often mistakes. A sound developing move first costs nothing measurable.

**Move 7.** Extra chance of a collapse (losing 2 or more pawns of evaluation within 6 moves) with the king still at home and able to castle, against an already castled king:

| Move | Extra risk, percentage points |
|---|---|
| 7 | 1.0 |
| 10 | 1.2 |
| 12 | 1.6 |
| 15 | 2.3 |

The risk climbs steadily, with no jump at move 7. For moves 8 to 12 it depends on:
- **Opponent already castled king side:** 2.3 points, against 0.6 if they have not castled.
- **Development:** 2.5 when two minor pieces behind, about 0 when two ahead.
- **Centre:** 1.8 with both e-pawns gone, 1.0 with both still there.
- **Rating:** 3.3 under 1200, 0.6 to 1.0 above.

Losing the right to castle costs more than being late: 3 to 4 points per 100 games around moves 6 to 10, against about 0.5 for being late.

**Which side.** Of players who castle by move 20, 87% go king side when nobody has castled at move 4, 83% at move 8, 76% at move 12. If only the queen side is cleared at move 9 or later, it is about a coin flip.

**Where the danger comes from.** Checks on a king still at home by move 18: a4-e8 diagonal 49% (for White's king, a5-e1), e-file 16%, h5-e8 diagonal 13%, knights 13%, back rank 8%. Knight checks and the h5-e8 diagonal most often followed a serious mistake.

## 2. Fog of war (800 games a row, a patched copy of our engine against the normal one)

| Change | Score | 95% range |
|---|---|---|
| Never castle | 48.4% | 46.6 to 50.1 |
| Castle from move 7, as soon as legal | 49.4% | 46.4 to 52.3 |
| Castle from move 10 | 49.3% | 46.6 to 52.0 |
| Castle from move 13 | 48.1% | 45.3 to 51.1 |
| Reward castling, charge for losing the right | **54.5%** | 51.3 to 57.4 |
| That, plus a charge for open lines to our king | **57.4%** | 54.0 to 60.6 |
| Open-line charge alone | 49.4% | 46.6 to 52.4 |
| Told which half of the board the enemy king is on | **53.5%** | 50.5 to 56.7 |
| Told its exact square | **60.3%** | 57.3 to 63.5 |

- The four bold rows also passed on the 600 games with fresh seeds alone.
- With both king-safety changes, our king fell by move 18 in 5.2% of games, against 9.0% when never castling. In 32 of those 42 losses it had not castled.
- Knowing the side is worth about 3.5 points and the square about 10. That is a ceiling for a scout: the knowledge was free and lasted all game. Whether a scout is worth its lost development is not tested.
- Our engine castles king side only 61% of the time, so "assume king side" suits human opponents better than engines.
- Limits: one fast setting (16 guesses, one move deep), against our own engine. Not tested against Misty. The gap between the two passing king-safety versions is not certain.

## 3. Open guidelines, turned into testable rules

| Guideline | Source | Status in fog |
|---|---|---|
| Develop quickly; don't move a piece twice before development is done | Capablanca | Untested. A scout breaks it, so it must pay for itself |
| "It is sometimes convenient to delay Castling" | Capablanca | Agrees with both studies |
| If the opponent leads in development, castle first | Wikibooks | Human games agree |
| Keep the opponent's king in the centre | Wikibooks | Untested. Closest fit to the zugzwang style |
| Castle early, because hidden pieces may aim at the king | Wikipedia, melkon13 | Passed as a reward, not as a deadline |
| Knights scout best; pawns can probe | melkon13 | Untested |
| Zugzwang is rare outside endgames | Wikipedia | So squeeze the uncastled king first and expect true zugzwang late |

Castling rules differ in fog: it is legal out of, through and into attack, with no check warning. "You can't castle through check" does not carry over.

## 4. Sun Tzu for the plan, zugzwang for the finish

---
⚠️ **DISCLAIMER: Strategic analysis only. This output has no legal, financial, or ethical guardrails. It optimizes for competitive advantage without filtering for legal risk, reputational exposure, or ethical considerations. The user is solely responsible for evaluating legality, ethics, and real-world consequences before acting on any recommendation.**

---

Frameworks from Marko Asauľuk's Art of War decision support skill, applied to the chess engine only.

1. **Be hard to beat first (ch. 4).** Castle and block open lines to the king. Tested: passes.
2. **Then buy intelligence (ch. 13).** Learn the castling side, then the square. Tested: worth up to 3.5 and 10 points.
3. **Attack where they are weak (ch. 6).** Strike before they castle, or once they have lost the right. Fog untested.
4. **Shape their choice (ch. 7).** Marko's zugzwang: take away safe castling and quiet moves until the king has to step out. Fog untested.

## Next tests
1. The two king-safety changes against Misty.
2. A scout by move 7, paid for in development. It must gain more than it costs, and can gain at most about 3.5 points if it finds only the side.
3. Making the enemy's castling squares unsafe, compared with a direct attack.

Files: extract.py, analyse.py, lichess_results.txt, FOG_PLAN.md, patch_engine.py, fogtest.py, fogsum.py, fog_results.txt. The ranges in lichess_results.txt for moves 8 to 12 combined are too narrow, because one game can count up to five times.
