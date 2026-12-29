# Code for the share of job postings that ask for AI skills, written from the paper

The study is "Emerging trends in AI skill demand across 14 OECD countries" (Borgonovi and others, OECD Artificial Intelligence Papers No. 2,
2023). The code goes from the vendor's posting and skill files of one country to the share of postings that ask for AI skills, by year.
**It has never been run on the authors' data. It has no result.** What was done and checked: [the report](../IMPROVEMENT-REPORT.md).

## The chain
1. `code/table_c1.py`: reads the 210 rows of Annex Table A C.1 (skill, cluster, generic or specific) from the paper's PDF. The list is never
   typed in the code.
2. `code/flag.py`: keeps postings from 1 January 2019 to 31 October 2022, flags a posting when its skills include at least two different
   generic or at least one specific skill of the table, and computes the share of all postings by year.
3. `code/run_all.py`: runs all of it and writes `shares.tsv`, `run_stats.tsv` and `annex_names_not_seen.txt`.

`code/settings.json` holds every setting, with the column names of the vendor's files; `out/choices.tsv` gives each choice its place in the
paper. `log/frozen.txt` is the note written before any run.

## How to run it on the vendor's files

Put `paper.pdf` and the folders `postings/` and `skills/` in one folder, set the column names in `code/settings.json`, then, from this folder:

    python3 code/run_all.py <inputs folder> [<output folder>]

The tests: `python3 test/run_tests.py <path to paper.pdf> [<checks file>]`.
