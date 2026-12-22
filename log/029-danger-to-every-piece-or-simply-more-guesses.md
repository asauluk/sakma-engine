---
title: Danger to every piece, or simply more guesses?
date: 2026-12-22
study: risk
verdict: passed
short: 52.3% and 52.0%, both by a thin margin
---
# Danger to every piece, or simply more guesses?

**Question.** The queen test (023) for all pieces, against the same engine given the extra time as more guessed boards.

**Pass rule, written before running.** Above 50% on 2,000 fresh games against the plain engine, and again against the one with more guesses (R15).

**Guess beforehand.** 40% that the check beats the plain engine, 25% that it also beats more guesses.

**Result.** 52.3% [50.3, 54.3] against the plain engine and 52.0% [50.1, 53.9] against more guesses. Two more boards alone also scored 52.1% [50.1, 54.1], which is more than we expected.

**Limit.** Every interval nearly touches 50%. One repeat on new seeds would settle it. Not tested against Misty or people.

**Why it is not caution.** It corrects a value up as often as down. Again, better information helped where risk appetite did not.

**Files.** `studies/risk/allpieces/`, `studies/risk/RESULTS.md`
