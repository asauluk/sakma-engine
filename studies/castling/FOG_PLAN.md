# Castling tests in fog, written before the main runs
Private patched copy of fog.cpp (patch_engine.py), net1, 16 guesses, depth 1, against the unpatched engine, colours swapped. A 100-game speed pilot of `base` and `both` was seen first.
1. Deadlines: castling banned before move k, forced as soon as legal from move k on. k = 7, 10, 13, never. Question: does score fall as k grows, and is there a break at 7?
2. Intel: our guesses of the enemy king limited to its true half of the board (`side`) or its true square (`exact`), all game. This is the most a scout could be worth, before its cost.
3. Fixes: castling bonus 60 and lost-rights cost 60 (`castle60`); 20 per unblocked line to our king while the enemy queen lives (`lines20`); both.
Pass: 95% interval of the score above 0.50, then repeated on new seeds.
