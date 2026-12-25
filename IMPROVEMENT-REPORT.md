# Improvement report: how programmers use AI assistants, counted again from the posted answers

| | |
|---|---|
| Study | Using AI-Based Coding Assistants in Practice: State of Affairs, Perceptions, and Ways Forward |
| Authors | Agnia Sergeyuk, Yaroslav Golubev, Timofey Bryksin, Iftekhar Ahmed, 2025 (Information and Software Technology) |
| Version used | arXiv version 2, November 2024, https://arxiv.org/abs/2406.07765v2 |
| Census score before | 4 of 7: code not published |
| Census score after | 7 of 7: our own code goes from the raw answers of the respondents, as posted, to the main output, which matches; mark "our code" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 2.44 dollars at API list prices: 1.49 for the searches, the code and its checks and 0.95 for the second check and this repository |

## 1. Summary
The authors posted the answers of their 481 respondents, but no code. This repository adds a short program that counts those answers and gives the paper's figures. The two main numbers match as printed: 60.7 percent of respondents use an AI assistant to generate tests, and 57.4 percent to generate new code (Figure 4). The new score means that anyone can go from the posted answers to these numbers with one command. The posted answers are raw: one row per respondent, not totals. They are the 481 responses that the authors kept from 547 complete ones, and that filter is not repeated here (section 5).

## 2. What the authors published
- Supplementary materials at Zenodo, license CC BY 4.0: https://doi.org/10.5281/zenodo.10854382. The archive holds the answers (481 rows, 173 columns), the questionnaire, charts on the respondents, and the list of codes and themes for the open questions. It holds no code.
- Two versions exist, of 10 June 2024 and 23 October 2024. This work uses the second.
- Searched on 25 December 2026: the list of versions at Zenodo (no newer one), GitHub (two searches for repositories, no result), and DataCite (only the Zenodo records above).

## 3. What was improved
- `code/survey.py` counts the answers. It gives the 44 bars of Figure 4, the share of respondents who use a tool, Figures 1, 2 and 3, and the correlations of Table 1.
- `code/printed.py` reads the printed values from the paper's PDF, so that no target is typed in the code.
- `code/run_all.py` runs all of it and writes each comparison to `out/`.
- `test/must_fail.py` makes five changes that must break the comparison, and runs the program once without its inputs.

## 4. How it was checked
The rule for the main numbers and the match rule were written before our code was run. The result was largely known by then: the census reading had already counted these columns.

| Check | Ours | Paper | Result |
|---|---|---|---|
| Generating tests, Figure 4 (292 of 481) | 60.7 | 60.7 | matches |
| Generating the new code, Figure 4 (276 of 481) | 57.4 | 57.4 | matches |
| Bars of Figure 4 equal at one decimal | 43 | 44 bars | one differs |
| Respondents who use at least one tool (405 of 481) | 84.2 | 84.2 | matches |
| Cells of Figure 1 equal at one decimal | 58 | 60 cells | two differ |
| Printed parts of Figure 2 equal in whole percent | 20 | 20 parts | matches |
| Printed parts of Figure 3 equal in whole percent | 69 | 69 parts | matches |
| Correlations of Table 1 equal at two decimals | 10 | 10 values | matches |
| Respondents with no entry at all in one of the five activities | 0 | none expected | passed |

- The bar and the two cells that differ are all 6 answers of 481, which is 1.247 percent. Ordinary rounding gives 1.2 and the figures print 1.3. They count as not equal.
- Diagnostic, not a match: if our shares are rounded first to two decimals and then to one (1.247, 1.25, 1.3), all 44 bars and all 60 cells agree. The paper does not say how it rounds, and this report makes no statement on it.
- All tests that must fail did fail: 547 respondents in place of 481, bars paired with their neighbour, 24 respondents left out, regular use only, and one respondent with every box of an activity empty.
- A run from a clean copy gave the same files.
- The first run had two reading errors of our own. The panels of Figure 3 were taken in the wrong order, and the check of the labels of Figure 4 lost its place. Both were corrected. No count or share changed.
- A second check, by an agent that did not build this, first counted Figure 4 with its own code: 292 and 276 of 481, the same as here. It added the check of empty answers, read the number of respondents from the paper instead of typing it, and took the printed values out of the tables in `out/`. No share changed.

## 5. What it does not do
- It does not repeat the filter from 547 complete responses to 481. The authors did not post the removed responses or the completion times.
- It does not rebuild Table 2 (reasons for not using assistants). The posted files do not say which answer received which code.
- It does not compute the charts on the respondents (experience, roles, languages).
- It gives no number for the United States. The posted answers hold no country.

## 6. Choices the paper does not state
- The denominator is all 481 respondents, also those who use no tool. An empty box means "not ticked": every respondent ticked at least one box in each activity, "None of the above" included, so nobody skipped the question.
- For "Other", the tick box is counted, not the text written in.
- Shares are rounded once, half up.
- A respondent could tick "None of the above" and a stage. No respondent did.
- Tied answers get average ranks in the correlations.
- Small parts of Figure 3 have no printed number. There are six, and they are listed as not printed.

The full list, with places in the paper, is in `out/choices.tsv`.

## 7. How to get the data
Both inputs are public and free, with no sign-in. The repository holds neither.
- The answers: https://zenodo.org/api/records/13991547/files/ai_assistants_survey.zip/content, saved as `ai_assistants_survey.zip`.
- The paper: https://arxiv.org/pdf/2406.07765v2, saved as `2406.07765v2.pdf`.

Checksums are in `improved/inputs/SOURCES.tsv`.

## 8. How to run it
From the folder `improved/`. Python 3.11 with PyMuPDF 1.27.2 and SciPy 1.13.1. A run takes a few seconds.

```
pip install -r code/requirements.txt
python3 code/run_all.py inputs
python3 test/must_fail.py inputs
```

## 9. Files
All in `improved/`.
- `code/`: our program and its requirements.
- `test/`: the tests that must fail.
- `inputs/`: the list of sources. The two files go here.
- `out/`: our shares with their result against the paper, the checks and the choices. Tools and stages are numbered in the order of the figures.
- `log/frozen.txt`: the rules written before the run, with dated additions. It names the output of the first run, which is left out here because it repeats many printed values of the paper.
