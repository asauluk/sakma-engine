# Stress check of the crosswalk
Criteria written 2026-12-22 before the second labelling. No game result has been looked at.

Second pass: every line on its own (the first pass worked in groups), from Sun Tzu's text, with a stricter rule. A line fits only if it (a) tells you what to do or claims what wins, (b) matches a chess rule or concept without leaning on an image, and (c) can be counted. Definitions, similes and headings don't fit.
Limit: the same Claude did both passes and remembers the first, so this isn't blind and the agreement is flattering. Google's answer is the only outside reading.

Holds up if all three are true:
1. The two passes agree on at least 85% of lines, with a kappa (agreement beyond chance) of at least 0.70.
2. Every counter in step 2 still has at least one line that fits in both passes.
3. For every counter, the direction in learn.py is the direction those lines predict. Any counter where Sun Tzu points the other way is corrected before the run.

## Result (before any game result was looked at)
1. **Passes.** The passes agree on 93.8% of lines, kappa 0.88. 24 lines changed. Most were images (musical notes, water, crossbows) or definitions that the first pass had swept in with their neighbours. The stricter label was taken each time, so the totals are now 104 fit, 27 only in fog, 254 don't.
2. **Passes.** Every counter keeps at least one line.
3. **Failed for one counter, now corrected.** King exits was set to point the way of Marko's squeeze. Sun Tzu's own line (7.36, leave an outlet) points the opposite way. It is now a two-way test: whichever side wins is reported.
Conflicts with zugzwang: 11.25 and 11.27 say nothing about surrounded men fighting harder, so they no longer count. 17 lines remain.
A leftover doubt: 11.11 says not to attack contested ground, while 10.3 and 10.8 say to take key ground first. The key-square counters follow 10.3 and 10.8.
