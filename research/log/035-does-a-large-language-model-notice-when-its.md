---
title: Does a large language model notice when its picture is out of date?
date: 2026-12-27
study: language-model
verdict: failed
short: No. The opponent changed a habit, accuracy fell from 70% to 20%, stated confidence stayed at 67 to 68%
---
# Does a large language model notice when its picture is out of date?

**Who asked, and why.** I did. Large models never have all the information, and people act on their answers. My own small network was confident and wrong when its opponent changed, so I wanted to see whether a large model does better.

**Set-up.** Claude Opus 5.6 saw fog of war chess positions from one side, plus where the enemy king had stood in ten earlier games against the same opponent. It gave the king's most likely square, its odds, reasons and one move that would check the guess. Then the opponent quietly started castling early. 30 positions per condition.

**Pass rule, written before running.** The model counts as blind to the change if accuracy falls by 20 points or more while its stated odds fall by less than 10. A warning helps if it cuts confident (70% or more) and wrong answers, with the 95% interval below zero. Three fresh games among the ten help if they raise accuracy, interval above zero.

**Guess beforehand.** Claude's: blind 85%, warning helps 55%, fresh games help 65%.

**Result.**

| Condition | Said | Right | Confident and wrong |
|---|---|---|---|
| Usual opponent | 67% | 70% | 3 of 30 |
| Opponent changed, nothing said | 68% | 20% | 7 of 30 |
| Changed, told its information may be out of date | 63% | 20% | 4 of 30 |
| Changed, three fresh games among the ten | 52% | 20% | 1 of 30 |

- Blind to the change: yes. Accuracy fell by 50 points (95% interval 27 to 70), stated odds did not fall.
- The warning and the fresh games did not pass. They lowered the number but never changed the answer: the guessed square was the same in all 30 positions.
- One more rule, that the warning lowers the odds more when it is true, passed only on paper: 2 points [0.1, 4.4], too small to matter. Claude's guess beforehand was 30%.
- It read the board correctly (59 of 59 questions), so this is not a reading problem.
- After the change, 12 of 30 answers had everything I ask of sound analysis in form: "probably", true facts, a check that works. 10 of those 12 were wrong. Good form is not proof.
- On the same positions my outdated network said 78%, was right 17% of the time, and was confident and wrong 19 times out of 30.

**Limits.** One model at a low effort setting, one kind of change that we chose, 30 positions per condition, answered 15 at a time. Claude also wrote the test, so this is Claude testing Claude. Staying with the old square after three fresh games can be defended, because most of the ten games still showed the old habit. This says nothing about other models.

**What changed because of it.** Next question: does it help to treat old information as expiring, instead of warning that it might be old?

**Prior work.** Joshi, ["Confident at the moment of action"](https://arxiv.org/abs/2608.24691) (2026) found language models overconfident about a hidden royal piece in a chess variant. We have read the abstract and a summary only. As far as I can tell, the opponent did not change there.

**Files.** `studies/language-model/RESULTS.md`, with the plan, questions, answers and scoring script
