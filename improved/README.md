# How programmers use AI assistants: shares counted from the posted answers

See [the report](../IMPROVEMENT-REPORT.md) for what was done and how it was checked, and [the README above](../README.md) for the inputs.

- `code/run_all.py`: the one command. `code/survey.py` counts the answers, `code/printed.py` reads the printed values from the paper's PDF.
- `test/must_fail.py`: changes that must break the comparison.
- `inputs/SOURCES.tsv`: address, date and checksum of the two input files, which are not in this repository.
- `out/`: our shares, each with "yes" or "no" for its agreement with the paper, the checks and the choices.
- `log/frozen.txt`: the rules written before the first run, with dated additions.
