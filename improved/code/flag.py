"""From the vendor's posting and skill files of one country to the share of postings that ask for AI skills, by year.

Rule (page 17 and Annex C, page 52): a posting is AI-related if its skills include at least two different generic or at least
one specific skill of Annex Table A C.1. Share = AI-related postings / all postings of the year (note to Figure 3.1).
Reading in chunks and the stop on a missing column follow the public build of row 349 of the census
(repository improve-349-demand-ai-skills-code, code/sample.py).
"""
import glob
import os
import sys

import pandas as pd

from table_c1 import norm


def _files(folder):
    fs = sorted(f for f in glob.glob(os.path.join(folder, "*")) if os.path.isfile(f) and not os.path.basename(f).startswith("."))
    if not fs:
        sys.exit("STOP: no file in " + folder)
    return fs


def _need_cols(f, sep, cols):
    head = pd.read_csv(f, sep=sep, nrows=0).columns
    miss = [c for c in cols if c not in head]
    if miss:
        sys.exit(f"STOP: {os.path.basename(f)} has no column {miss}; set the names of your delivery in code/settings.json")


def categories(rows):
    """Normalized skill name -> generic or specific. A name listed twice must carry one category."""
    cat = {}
    for r in rows:
        k = norm(r["skill"])
        if k in cat and cat[k] != r["category"]:
            sys.exit(f"STOP: Table A C.1 lists '{r['skill']}' as both generic and specific")
        cat[k] = r["category"]
    return cat


def read_postings(folder, st, stats):
    jc, dc, cc = st["posting_cols"]["job_id"], st["posting_cols"]["date"], st["country_col"]
    use = [jc, dc] + ([cc] if cc else [])
    parts = []
    for f in _files(folder):
        _need_cols(f, st["file_sep"], use)
        for ch in pd.read_csv(f, sep=st["file_sep"], usecols=use, dtype=str, chunksize=st["chunk_rows"]):
            if cc:
                ch = ch[ch[cc] == st["country_value"]]
            parts.append(ch[[jc, dc]])
    p = pd.concat(parts, ignore_index=True).rename(columns={jc: "job_id", dc: "date"})
    stats["posting_rows"] = len(p)
    stats["postings_without_id"] = int(p["job_id"].isna().sum())
    p = p[p["job_id"].notna()]
    dup = p["job_id"].duplicated()
    stats["repeated_posting_ids"] = int(dup.sum())
    if dup.any():
        if st["duplicate_ids"] == "stop":
            sys.exit(f"STOP: {int(dup.sum())} repeated posting ids")
        if st["duplicate_ids"] != "once":
            sys.exit("STOP: duplicate_ids must be once or stop")
        p = p[~dup]
    d = pd.to_datetime(p["date"], errors="coerce")
    stats["postings_without_valid_date"] = int(d.isna().sum())
    lo, hi = st["years"]
    keep = d.notna() & (d.dt.year >= lo) & (d.dt.year <= hi) & (d <= pd.Timestamp(st["last_day"]))
    stats["postings_outside_window"] = int((d.notna() & ~keep).sum())
    p = p[keep].assign(year=d[keep].dt.year.astype(int), month=d[keep].dt.month.astype(int))
    stats["postings_kept"] = len(p)
    return p.set_index("job_id")[["year", "month"]]


def _is_ai(names, cat, match):
    """names: normalized skill names of the delivery -> their category, or None."""
    if match == "exact":
        return names.map(cat)
    if match == "substring":  # planted error, for the tests only
        keys = sorted(cat, key=len, reverse=True)
        return names.map(lambda s: next((cat[k] for k in keys if k in s), None))
    sys.exit("STOP: match must be exact")


def ai_postings(folder, st, cat, kept_ids, stats):
    """Posting ids that meet the rule; also the ids with at least one skill row, and the Annex names seen."""
    jc, sc = st["skill_cols"]["job_id"], st["skill_cols"]["skill"]
    hits, with_skill, seen = [], set(), set()
    stats["skill_rows"] = stats["skill_rows_of_postings_not_kept"] = 0
    for f in _files(folder):
        _need_cols(f, st["file_sep"], [jc, sc])
        for ch in pd.read_csv(f, sep=st["file_sep"], usecols=[jc, sc], dtype=str, chunksize=st["chunk_rows"]):
            ch = ch.dropna().rename(columns={jc: "job_id", sc: "skill"})
            stats["skill_rows"] += len(ch)
            inside = ch["job_id"].isin(kept_ids)
            stats["skill_rows_of_postings_not_kept"] += int((~inside).sum())
            ch = ch[inside]
            with_skill.update(ch["job_id"].unique())
            ch = ch.assign(name=ch["skill"].map(norm))
            ch = ch.assign(category=_is_ai(ch["name"], cat, st["match"])).dropna(subset=["category"])
            seen.update(ch["name"].unique())
            hits.append(ch[["job_id", "name", "category"]])
    h = pd.concat(hits, ignore_index=True).drop_duplicates()  # a name repeated in one posting counts once
    n = h.groupby(["job_id", "category"])["name"].nunique().unstack(fill_value=0)
    for c in ("generic", "specific"):
        if c not in n:
            n[c] = 0
    ai = n.index[(n["generic"] >= st["min_generic"]) | (n["specific"] >= st["min_specific"])]
    return set(ai), with_skill, seen


def shares(posts, ai, with_skill, st):
    p = posts.assign(ai=posts.index.isin(list(ai)))
    if st["denominator"] == "with_skill":
        p = p[p.index.isin(list(with_skill))]
    elif st["denominator"] != "all_postings":
        sys.exit("STOP: denominator must be all_postings or with_skill")
    y = p.groupby("year").agg(postings=("ai", "size"), ai_postings=("ai", "sum"))
    if st["year_share"] == "pooled":
        y["share_pct"] = 100 * y["ai_postings"] / y["postings"]
    elif st["year_share"] == "mean_of_months":
        m = p.groupby(["year", "month"])["ai"].mean()
        y["share_pct"] = 100 * m.groupby("year").mean()
    else:
        sys.exit("STOP: year_share must be pooled or mean_of_months")
    return y.reset_index()
