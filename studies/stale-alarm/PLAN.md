> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited. Rules, numbers and verdicts are unchanged.

# An alarm for outdated guesses (chess only). Written 2026-12-22, before any game was run

**Question.** Can the engine tell, from its own sight alone, that its guess about hidden pieces no longer fits the opponent?

**Prior work found first.** General tools exist: PITMonitor (arXiv 2603.13156, 2026) raises an alarm when a model's calibration changes but needs the truth for every case; world-model error is used to spot unfamiliar situations in robots (arXiv 2503.02552, 2025). Opponent-change detectors in games watch actions or results (Deep BPR+ 2018, SafeAdapt-Poker 2026). StratFormer (2026) leaves changing opponents to future work. Not found in a targeted search: such an alarm for a learned guess about hidden pieces, fed only by what comes into view. So the open part is this use and its odd labels, not the statistics.

**Signal.** Before its move the engine gives odds for every hidden square. Its own move brings some of them into view, with nothing moved in between. Excess surprise = sum over those squares of (-log odds given to what is there) minus (the surprise the odds themselves expect). Squares that come into view are not a random sample, so it is compared with the usual value in calibration games against the known opponent, by stage (plies 0-15, 16-31, 32-55, 56+), not with zero.

**Alarm.** One number per game (sum over turns of signal minus usual), divided by its spread in calibration games. Running total C = max(0, C + z - 0.25). Alarm when C passes h, with h set on calibration games so that 5% of 100-game runs against the known opponent give a false alarm. Same recipe for two rivals: the game result (losses above usual) and the engine's own doubt (average entropy of hidden squares above usual).

**Set-up.** Own copy of the engine. Observer: one move ahead, 16 boards, move 7 rule. Seeds 400,000,000 to 419,999,999, this study only.
- Observer with net2. Known opponent: the same engine. Changed: no move 7 rule; right-wing habit (.06); left-wing habit (-.06); squeeze style (40, 30); three moves ahead (8 kept); "sacrifice first" style; an opponent that guesses at random. Harmless change expected: 32 boards instead of 16.
- Observer with net1, the failure we already had. Known opponent: no move 7 rule. Changed: move 7 rule.
- 1,000 calibration games per observer, 1,000 fresh games against each known opponent, 600 per change. Runs are drawn from those games without repeats (2,000 runs).

**Truly stale** (needs the truth, for judging only): the same excess surprise over ALL hidden squares rises against the known opponent, interval above 0, by at least 5% of the usual loss per hidden square.

**Pass rules.**
- P1 past failure: net1 against castling opponents raises the alarm within 50 games in at least 80% of runs.
- P2 false alarms: at most 10% of 100-game runs on fresh games against the known opponent, for both observers.
- P3 better than watching results: among truly stale cases, fewer games to the alarm (median, runs cut at 100) than the result alarm in at least two thirds of them.
- The alarm passes only if P1, P2 and P3 all hold.
- P4, about the gap itself: the engine's own doubt gives no warning, meaning its alarm fires within 50 games in under half the runs of the past failure.
- Reported: how the signal ranks the cases against true staleness, and every case.

**Claude's odds.** P1 85%, P2 75%, P3 70%, all three 45%, P4 55%.
