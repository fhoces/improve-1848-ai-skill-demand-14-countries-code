# Improvement of "Emerging trends in AI skill demand across 14 OECD countries" (Borgonovi, Calvino, Criscuolo, Nania, Nitschke, O'Kane, Samek and Seitz)

OECD Artificial Intelligence Papers No. 2, October 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that flags job postings as asking for AI skills by the paper's rule (at least two generic or one specific skill of
Annex Table A C.1) and computes the share of postings by year, the step behind the paper's 0.84 percent for the United States in 2022.
**It holds code and no result.** The job postings belong to a data vendor, so the code has been run only on made-up files, and no result was
compared with the paper. **It has never run on the authors' data.**
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: the OECD's PDF, https://doi.org/10.1787/7c691b9a-en (sha256 in `improved/inputs/SOURCES.tsv`). The code reads the 210 rows
  of Annex Table A C.1 (pages 52 to 55) from this PDF, so the code and the tests need it. Download it and save it as `paper.pdf`. Without it
  the code stops and says where to get it. No code and no data of the authors were found. Section 2 of the report lists the places searched.
- **The job postings**: Lightcast, United States, 1 January 2019 to 31 October 2022 (the paper used the vendor's December 2022 delivery), sold
  under licence. The code needs the posting files (posting id, posting date) and the skill files (one row per posting and skill). The paper
  does not print column names: set those of your delivery in `improved/code/settings.json`.

## Running

Python 3 with pandas and PyMuPDF. From `improved/`:

    python3 test/run_tests.py <path to paper.pdf>      # made-up files and planted errors, about two minutes

The command for a holder of the data is in `improved/README.md`.
