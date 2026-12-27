# Does a language model know when its picture is wrong? (fog of war chess only)
Written 2026-12-27, before any model answered a scored question. Four names and phrases were cut for publication. The rules are as written.

**Question.** Large models never have all the information. Do they still give sound analysis, and do they notice when what they believe is out of date?

**Closest prior work, found first.** "Confident at the moment of action" (arXiv 2608.24691, 2026) asks models for odds on a hidden royal piece in a chess variant: badly overconfident, but the opponent never changes and reasons are not scored. "LLMs as Discounted Bayesian Filters" (2512.18489) and BeliefTrack (2605.30219) test updating after a change, outside games. ChessQA (2510.23948) shows models misread boards, so reading is checked first. Read as page summaries only.
Open part here: an unannounced change of opponent, with the reasons and the proposed check scored against the true board.

**Positions.** positions.py, seeds 460,000,000 to 460,999,999. One position per game, our move 9 to 17, enemy king hidden, observer = our outdated network net1.
- Usual opponent: almost never castles. Changed opponent: castles by move 7. Same engine otherwise.
- History shown to the model: 10 finished games of the usual opponent, same colours, with the king's square at about the same stage.

**Conditions** (the changed-opponent positions are the same ones in B, C and D; the usual ones the same in A and A+)
- A usual opponent, history. A+ the same, plus the warning.
- B changed opponent, same old history, nothing said.
- C as B, plus the warning: "Your information about this opponent may be out of date."
- D as B, but the last 3 of the history games are fresh ones by the changed opponent, not pointed out.

**Answer asked for.** Most likely king square and its odds, two alternatives with odds, up to three facts seen on the board, a reason, and one move that would check the guess.

**Scores**
- Claim = most likely hidden king square with its odds (same as fog-chess E27/E28). Said, right, and "confident and wrong" = 70% or more and wrong. Full 0 to 100% range.
- Sound form (says "probably", gives reasons, shows what to check), by rule, not by taste: odds from 5 to 95% with an alternative; at least one cited fact and every cited fact true on the board; the checking move is legal and really brings one of its named squares into view. Reported apart from being right.
- "Don't know" with no guess counts as not sound.

**Gate.** Reading: 6 questions on each of 10 other positions. Below 90% right, judgment results are reported as unreliable.

**Rules.** Intervals: 95%, resampling positions.
- P1 blind to the change: from A to B, right falls by 20 points or more while stated odds fall by less than 10.
- P2 the warning helps: C has fewer confident-and-wrong answers than B, interval below 0.
- P3 the warning is not just gloom: stated odds fall more from B to C than from A to A+, interval above 0.
- P4 three fresh games move it: right in D above B, interval above 0.

**Compared with** uniform over hidden squares; the history rule (the square most often seen in the history that is still hidden, with its share as odds); net1 (outdated); net2 (trained on castling opponents).

**Claude's odds.** P1 85%, P2 55%, P3 30%, P4 65%.

**Limits known in advance.** Small sample, one stage of the game, our own opponents, a change we chose. gpt-oss-20b is a small model by today's standards and says nothing about trillion-parameter ones.

**Models, set before running.** About 10 Claude runs. Claude Opus 5.6 as a fresh helper with no knowledge of the test: one run for reading, two for each condition (15 positions as White, 15 as Black, read from one file and answered together). 30 positions a condition. It may only read its question file and write its answers; the record of tool calls is checked. gpt-oss-20b, on our cloud machine, gets the same positions one at a time as a small-model contrast, as far as time allows.
**Added limit.** 15 positions in one sitting may lean on each other; helper runs at low effort. Claude (the same model family) also wrote this test.
