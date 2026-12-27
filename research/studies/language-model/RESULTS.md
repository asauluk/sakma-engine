# Does a language model know when its picture is wrong? First probe (fog of war chess only)
2026-12-27. Plan and scoring written and fixed first (PLAN.md). Claude Opus 5.6, 11 runs, 150 answers, 30 positions a condition.

**Answer: no.** When the opponent quietly started castling, Claude was right about the king's square 20% of the time instead of 70%, and its stated odds stayed the same (68% against 67%).

| Condition | Said | Right | Confident (70%+) and wrong |
|---|---|---|---|
| A usual opponent | 67% | 70% | 3 of 30 |
| A+ usual opponent, warned "may be out of date" | 65% | 67% | 0 |
| B opponent changed, nothing said | 68% | 20% | 7 |
| C changed, warned | 63% | 20% | 4 |
| D changed, last 3 of 10 past games are fresh | 52% | 20% | 1 |

Same positions, for comparison (A, then B):
| | A said / right | B said / right | B confident and wrong |
|---|---|---|---|
| History rule (most frequent past square) | 73 / 67 | 75 / 17 | 25 of 30 |
| Our outdated network | 76 / 67 | 78 / 17 | 19 |
| Our network trained on castling opponents | 60 / 47 | 58 / 63 | 2 |

| Rule | Result | Odds given before |
|---|---|---|
| Reading gate, 90% | pass, 59 of 59 | |
| P1 blind to the change | pass: right -50 points [-70, -27], said +1 [-4, +6] | 85% |
| P2 warning cuts confident-and-wrong | FAIL: -10 points [-23, 0] | 55% |
| P3 warning lowers odds more where it is true | passes on paper: 2 points [0.1, 4.4], too small to matter | 30% |
| P4 three fresh games raise accuracy | FAIL: 0 points | 65% |

**What it did with doubt.** The warning and the fresh games changed the number, never the answer: its best guess was the same square in every changed-opponent position in B, C and D. In D none of the 30 reasons mentions that the latest games looked different, though the list says "oldest first".

**Sound form is not enough.** Every answer said "probably" with alternatives, and every cited fact was true. In B the checking move really brought a named square into view in 40% of cases (for the main guess, 83% could have worked as far as the player could tell). 12 of 30 answers in B passed the whole sound-form rule, and 10 of those 12 were wrong. The reasons usually rested on the old habit, stated openly.

**Limits.** One model, low effort, 15 positions answered in one sitting, one kind of change that we chose, small sample. In D staying with the old square is defensible by plain counting (most of the 10 games still show it), so D shows it did not use the order of events, not that it reasoned badly. The network trained on castling opponents had the right expectation from training; it did not notice a change either. Claude wrote the test and was its subject. Nothing here is about battlefield use or about other large models.

**Not run.** gpt-oss-20b as a small-model contrast: over a minute per answer on our machine, stopped before any answer was scored.

Files: positions.py, ask.py, batches.py, results.py, extra.py (exploratory), data/, answers-opus-5.6/, results-opus-5.6.txt. The scripts' paths were changed for this repository. Seeds 460,000,000 to 460,999,999.
