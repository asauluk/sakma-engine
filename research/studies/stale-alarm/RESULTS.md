# An alarm for outdated guesses: results (chess only)

Rules written first (PLAN.md), thresholds and scoring code frozen before the test games (FROZEN.sha256). 9,000 fresh games plus 2,000 for setting the alarm. **Verdict: the alarm failed.** Three of the four single tests passed, but the main one did not.

| Test | Result | Verdict | Claude's odds |
|---|---|---|---|
| P1 Catches the past failure within 50 games in 80% of runs | 12% (28% within 100 games) | Failed | 85% |
| P2 False alarms at most 10% in 100 games | 7% and 6% | Passed | 75% |
| P3 Faster than watching results, in two thirds of stale cases | 2 of 3 | Passed | 70% |
| All three | | Failed | 45% |
| P4 The engine's own doubt gives no warning of the past failure | It never fired | Passed | 55% |

**The problem itself is confirmed.** Old network against castling opponents: when it was fairly sure of the king's square (45 to 95%), it averaged 74% confidence and was right 23% of the time (7,108 guesses). Over every guess above 45% it was 83% and 48%. Its doubt did not rise, and its score stayed at 50%.

| Opponent change | Truly stale (rise in unexpected error) | Alarm within 100 games | Result alarm | Own doubt |
|---|---|---|---|---|
| Past failure, castling | Yes, +13.3% | 28% | 18% | 0% |
| No move 7 rule | Yes, +12.4% | 80% | 5% | 22% |
| Left-wing habit | Yes, +7.7% | 78% | 0% | 92% |
| Squeeze style | Just under the 5% line, +4.1% | 84% | 2% | 0% |
| Right-wing habit | Just under the line, +3.9% | 53% | 1% | 55% |
| Three moves ahead | No | 3% | 42% | 0% |
| Sacrifice first | No | 18% | 2% | 0% |
| Random guesser | No | 0% | 0% | 0% |
| 32 boards | No | 1% | 15% | 6% |

An alarm that is shown every hidden square catches the past failure every time, at a median of 11 games. So the statistics work and the view is the limit.

**Why it missed (checked afterwards, 200 development games a side, exploratory).** The engine's favourite king square came into view on only 3% of the turns when it was fairly sure, about one check every two games. The error sat on a square it almost never looked at.

**Limits.** One engine family, one move ahead, changes made by us, a one-sided alarm fitted to a known opponent. "Stale" uses a 5% line we chose beforehand.

**Next idea, not run.** Follow the king guess alone instead of mixing it with every square, or now and then look at the favourite square on purpose to test the guess. Either needs its own rule and new seeds.

Files: watch.py (cases, seeds), run.py, alarm.py (scoring), results.json, diag/why.py. Seeds 400,000,000 to 419,999,999.

The game files (9 MB) are not included; the seeds rebuild them. File paths were edited for publication, so FROZEN.sha256 matches the original files and not these copies.
