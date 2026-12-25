# Improvement of "Using AI-Based Coding Assistants in Practice: State of Affairs, Perceptions, and Ways Forward" (Sergeyuk, Golubev, Bryksin and Ahmed)

Information and Software Technology, 2025 (version used: arXiv 2406.07765, version 2, November 2024).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: a short Python program, written by the
census project, that counts the posted answers of the 481 respondents and gives the shares of Figure 4 and of the other figures. Everything is in
`improved/`. It holds none of the authors' materials: no answers, no questionnaire, no paper.

## Where to get the original materials

- **The paper**: https://arxiv.org/pdf/2406.07765v2, saved as `2406.07765v2.pdf`. The program reads the printed values from it.
- **The authors' supplementary materials** (public, CC BY 4.0), with the answers, one row per respondent:
  https://zenodo.org/api/records/13991547/files/ai_assistants_survey.zip/content, saved as `ai_assistants_survey.zip`. The page of the record is
  https://doi.org/10.5281/zenodo.13991547. The authors published no code.

## Running

Python 3.11. From `improved/`, with the two files in `inputs/`:

    pip install -r code/requirements.txt
    python3 code/run_all.py inputs       # a few seconds; writes out/
    python3 test/must_fail.py inputs     # changes that must break the comparison
