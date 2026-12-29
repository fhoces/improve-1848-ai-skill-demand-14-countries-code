"""One command: python3 code/run_all.py <inputs folder> [<output folder>]

The inputs folder holds paper.pdf (the OECD's PDF of the paper) and the vendor's files in postings/ and skills/ (names in
code/settings.json). Writes shares.tsv (share of postings that ask for AI skills, by year), run_stats.tsv and
annex_names_not_seen.txt in the output folder (default: out/ next to code/).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from flag import ai_postings, categories, read_postings, shares  # noqa: E402
from table_c1 import norm, read_table_c1  # noqa: E402


def main(inputs, out, settings=None):
    st = settings or json.load(open(os.path.join(HERE, "settings.json")))
    if not os.path.isdir(inputs):
        sys.exit("STOP: no inputs folder " + inputs)
    os.makedirs(out, exist_ok=True)
    rows = read_table_c1(os.path.join(inputs, st["paper_pdf"]))
    cat = categories(rows)
    stats = {"table_c1_rows": len(rows), "table_c1_names": len(cat),
             "generic_names": sum(v == "generic" for v in cat.values()),
             "specific_names": sum(v == "specific" for v in cat.values())}
    posts = read_postings(os.path.join(inputs, st["postings_dir"]), st, stats)
    ai, with_skill, seen = ai_postings(os.path.join(inputs, st["skills_dir"]), st, cat, set(posts.index), stats)
    res = shares(posts, ai, with_skill, st)
    res.to_csv(os.path.join(out, "shares.tsv"), sep="\t", index=False, float_format="%.4f")
    with open(os.path.join(out, "run_stats.tsv"), "w") as f:
        for k, v in stats.items():
            f.write(f"{k}\t{v}\n")
    with open(os.path.join(out, "annex_names_not_seen.txt"), "w") as f:
        f.write("".join(r["skill"] + "\n" for r in rows if norm(r["skill"]) not in seen))
    print(res.to_string(index=False))
    return res, stats


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out"))
