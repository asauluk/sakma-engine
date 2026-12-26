# The research behind the engine

Every idea was tested the same way: write the pass rule, play the games, then play fresh ones before believing it. Failures are kept.

- [LOG.md](LOG.md): every experiment in one table, with a short page for each
- [GAPS.md](GAPS.md): what seems to be missing in the field, and our record of errors and fixes
- [studies/](studies/README.md): full plans, scripts and raw results

## Add an experiment

```
python research/lab.py new "Does scouting early help?"
```

This creates a numbered file in `research/log/`. Write the pass rule before running anything. Then fill in the result, set `verdict` and `short`, and run:

```
python research/lab.py index     # rebuilds LOG.md
python research/lab.py check     # looks for files that should stay private
```
