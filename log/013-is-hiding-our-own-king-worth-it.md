---
title: Is hiding our own king worth it?
date: 2026-12-22
study: engine
verdict: failed
short: Knowing about the attack was the whole gain
---
# Is hiding our own king worth it?

**Question.** Reward moves that leave the enemy unsure where our king is.

**Pass rule, written before running.** 95% interval of the score above 50%, first for a version allowed to peek at the enemy's memory, then for a fair one (E15).

**Result.** The peeking version scored 63.9%, the fair one 50.2% [47.2, 53.1].

**Error found, and the fix.** The peek also leaked whether our king was under attack. Given only that one fact, the engine scored 65.6%. So none of the gain came from hiding.

**What changed because of it.** It pointed to the danger sense (018).

**Files.** `studies/engine/hide.py`, `hide_fair.py`, `hide_seen.py`
