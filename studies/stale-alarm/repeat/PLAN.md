> **About this copy.** This is the working record: pass rules first, results added below them. For publication, file paths and some role names were edited. Rules, numbers and verdicts are unchanged.

# Repeat of the king guess alarm: plan, written before any main game

2026-12-22. Follows ../look/RESULTS.md. The alarm is frozen exactly as it was: same signal, same usual means, spreads and
thresholds (frozen.json is a byte copy of ../look/frozen.json). Nothing is refitted for rules R1 to R3.
Observer: same engine, never looking ("free alarm") or looking at price limit 0.15.

## Enemies the alarm has never met (both against the current network)
- Castles long: always aims for the queen's side, never castles short.
- Walking king: never castles, brings its king to the middle of its second rank.
They were kept because, on 100 development games each (seeds 459,500,000 on), the guess was wrong over ALL fairly sure turns:
said 77%, right 55% and 58%, against said 75%, right 76% for the known enemy. That uses the truth. What the alarm would see was not computed.
They are built by us, so they are new to the alarm but not independent of us. Both make a larger error than dropping the move 7 rule (said 77%, right 65%).

## Games (seeds 440,000,000 to 459,999,999), per arm
Known enemy, old network 2,000. Known enemy, current network 2,000 never looking, 4,000 looking. Past failure 1,000. No move 7 rule 1,000.
Castles long 1,000. Walking king 1,000. Total 18,000.

## Pass rules
- R1 the free alarm holds up: past failure caught within 50 games in at least 80% of runs, and false alarms at most 10% per 100 games with both networks.
- R2 it catches what it never met: free alarm catches BOTH new enemies within 50 games in at least 50% of runs (the bar used for the second kind of change last time).
- R3 no move 7 rule caught within 50 games in at least 50% of runs, free alarm. It failed last time and nothing was changed, so a fail is expected.
- R4 looking is worth it, all of: (a) at least a quarter shorter average wait on the past failure, 95% interval of the difference excluding zero;
  (b) the interval also excludes zero when means, spreads and thresholds are reset from this round's known games and those games are resampled too
  (this answers the weakness found last time); (c) false alarms at most 10% with both networks; (d) price: lower end of the 95% interval above 47%.
If R1 holds, the free alarm counts as repeated. If R2 also holds, it counts as working beyond the failure it was built on. If R4 fails, looking is dropped.
Also reported, no rule: an alarm built the same way on game results alone, so we see if the king guess tells us more than the score does.

## Claude's odds, before any game
R1 75%. R2 40%. R3 5%. R4 30%.
