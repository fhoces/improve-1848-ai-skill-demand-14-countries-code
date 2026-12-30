# Improvement report: Emerging trends in AI skill demand across 14 OECD countries

| | |
|---|---|
| Study | Emerging trends in AI skill demand across 14 OECD countries |
| Authors | Francesca Borgonovi, Flavio Calvino, Chiara Criscuolo, Julia Nania, Julia Nitschke, Layla O'Kane, Lea Samek and Helke Seitz (OECD), 2023 |
| Version used | OECD Artificial Intelligence Papers No. 2, October 2023, https://doi.org/10.1787/7c691b9a-en |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code for the step from the vendor's postings to the main number, written from the paper; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5 (search, code and tests), under the census project's improvement protocol |
| Cost | 4.39 dollars at API list prices: 2.30 for the searches, the code and its checks and 2.09 for the second check and this repository |

## 1. Summary
The paper's main number is that in 2022, 0.84 percent of US online job postings asked for AI skills (page 20 and Figure 3.2).
It comes from job postings sold by a vendor, Lightcast, and the authors published no code. This improvement adds code that
reads the authors' printed list of 210 AI skills from the paper, flags each posting by the authors' rule and computes the share
by year, tested on made-up files. The new score means that anyone with the vendor's US postings can run the authors' stated
method with one command. The code has never run on the real postings, so the 0.84 is not reproduced here.

## 2. What the authors published
The paper (PDF) and its OECD page. Searched on 28 December 2026: GitHub (two searches for the title words), DataCite (title
search), the OECD page of the paper (links to the PDF and general OECD data pages only; the paper has no StatLinks). An
earlier search by the census project (11 December 2026: Zenodo, Harvard Dataverse, GitHub, a web search) also found nothing.
No code, data or table of results by country is published with the paper.

## 3. What was improved
`code/table_c1.py` reads Annex Table A C.1 (pages 52 to 55) from the OECD's PDF: each skill name, its AI skill cluster and its
category (generic or specific). A row is split into skill and cluster by the seven cluster names, which are read from the
sentence on page 26 that lists them. The list is never typed into the code.

`code/flag.py` reads the vendor's posting files (posting id, posting date) and skill files (posting id, skill name), keeps
postings from 1 January 2019 to 31 October 2022, flags a posting as asking for AI skills when its skills include at least two
different generic or at least one specific skill of the table, and computes the share of all postings by year.

`code/run_all.py` runs the whole chain with one command. `code/settings.json` holds every choice the paper leaves open, each
with its place in the paper.

## 4. How it was checked
The checks were run by the builder on 28 December 2026 and again, with two more planted errors, at the second check the same day (`out/checks.txt`, 21 of 21 passed).
- The table read gives 210 rows, every category generic or specific, and seven clusters.
- Made-up files shaped like the vendor's (several files per folder, blank company names, posting ids that repeat, blank dates,
  postings after October 2022, posting dates on every day of the month, skill names in another case, skill rows with no posting)
  carry a known share for each year.
  The code gives the same postings, AI postings and share in every year (for example 2022: 0.8823 against 0.8823), and the
  same under the two alternative settings.
- Nine planted errors change the result and are caught: one generic skill enough, generic and specific swapped, a
  denominator of postings with a skill, postings of November and December 2022 kept, 31 October 2022 dropped, a match on part
  of a skill name, a repeated posting counted twice, a skill repeated in one posting counted twice, and the skill listed twice
  in the table counted as two generic skills.
- A missing folder and a wrong column name stop the run with a message.
- The same results came out of a clean copy in a new folder.
A second check by a new agent wrote its own version of the rule from the paper before reading this code and ran it on the
same made-up files: the same postings, AI postings and shares in every year, under both alternative settings. It found two
planted errors that the first tests could not catch: the made-up dates stopped at the 28th of each month, so dropping
31 October 2022 went unseen, and no made-up posting held only the skill that the table lists twice. Both were added to the
made-up files and the tests. The code itself did not change.

## 5. What it does not do
It does not give the 0.84 or any other number of the paper: that needs the vendor's US postings. Made-up data never count.
It covers the US and the other English-speaking countries, whose skills use the vendor's taxonomy. It does not cover the nine
European countries: their skills use another taxonomy (ESCO), and the translated keyword lists of page 17 are not printed. It
does not search the free text of a posting, and it does not rebuild the industry, occupation, cluster or employer results.

## 6. Choices the paper does not state
Every choice is a setting with its default and its place in the paper (`out/choices.tsv`). The ones that matter most:
- What is matched. Default: the vendor's skill tags of each posting, by exact name. Annex C calls the table "the list of AI
  skills from Lightcast data", while page 17 says postings were classified when "the text of the posting" contained the
  keywords. The paper does not say plainly which of the two was done. A free-text search is not built.
- Denominator. Default: all postings of the country and year (note to Figure 3.1). Alternative: postings with at least one
  skill.
- Share of a year. Default: AI postings of the year over all postings of the year (note to Figure 3.1). Alternative: the mean
  of the monthly shares, since the note to Figure 3.2 speaks of an "average share".
- Repeated postings. The vendor removes them before delivery (Box 2.1). A posting id that still repeats counts once.
- "Soft Computing" appears twice in the table, in two clusters, generic both times. The code counts it once, as one generic
  skill: a posting with only this skill is not flagged. The table has 210 rows and 209 names; page 26 speaks of 211 skills.

## 7. How to get the data
- The paper: the OECD's PDF, free, from https://doi.org/10.1787/7c691b9a-en. The census project used its saved copy (sha256
  in `inputs/SOURCES.tsv`).
- The postings: Lightcast job postings for the United States, 2019 to October 2022 (the paper used the vendor's December 2022
  delivery). They are sold by the vendor; access needs an agreement with Lightcast. Not obtained.
The repository holds no data.

## 8. How to run it
Python 3 with pandas and PyMuPDF. From the folder `improved/`: put the paper's PDF as `paper.pdf` and the vendor's files in
`postings/` and `skills/` in one folder, set the column names in `code/settings.json`, then:
`python3 code/run_all.py <inputs folder> [<output folder>]`
It writes `shares.tsv` (postings, AI postings and share by year), `run_stats.tsv` (rows dropped at each step) and
`annex_names_not_seen.txt` (table names never seen in the delivery, a check of the taxonomy version).
The tests, from the folder `improved/`: `python3 test/run_tests.py <paper.pdf> [<checks file>]` (made-up files and planted
errors, about two minutes).

## 9. Files
- `improved/code`: `table_c1.py`, `flag.py`, `run_all.py`, `settings.json`.
- `improved/test`: `make_fake.py` (made-up files with known shares), `run_tests.py`.
- `improved/out`: `checks.txt`, `choices.tsv`.
- `improved/log`: `frozen.txt` (the note written before the code).
- `improved/inputs`: `SOURCES.tsv`.
