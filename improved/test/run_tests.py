"""Tests on made-up files. Usage: python3 test/run_tests.py <paper.pdf> [<checks file>]

1. The table read: 210 rows, categories generic or specific, seven clusters.
2. The build's shares on made-up files equal the true shares planted in them (default settings, and the two switches).
3. Planted errors must fail: each changes a setting or one line of a copy of the code, and the shares must then differ.
No number printed in the paper is used here: the paper's 0.84 cannot be reached without the vendor's data.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")
sys.path.insert(0, HERE)
sys.path.insert(0, CODE)

from make_fake import build  # noqa: E402
from table_c1 import read_table_c1  # noqa: E402

lines, fails = [], 0


def check(name, ok, a="", b=""):
    global fails
    fails += not ok
    lines.append(f"{'passed' if ok else 'FAILED'}\t{name}\t{a}\t{b}")


def run(code_dir, inputs, st):
    out = tempfile.mkdtemp()
    sp = os.path.join(out, "settings.json")
    json.dump(st, open(sp, "w"))
    prog = ("import json,sys; sys.path.insert(0, sys.argv[1]); import run_all; "
            "r,_ = run_all.main(sys.argv[2], sys.argv[3], json.load(open(sys.argv[4]))); "
            "print(json.dumps({str(int(y)): [int(p), int(a), float(s)] for y,p,a,s in r[['year','postings','ai_postings','share_pct']].values}))")
    p = subprocess.run([sys.executable, "-I", "-c", prog, code_dir, inputs, os.path.join(out, "o"), sp], capture_output=True, text=True)
    if p.returncode:
        return {"error": (p.stdout + p.stderr).strip()[-300:]}
    return json.loads(p.stdout.strip().splitlines()[-1])


def same(res, truth, key):
    return "error" not in res and all(
        res[y][0] == (truth[y]["with_skill"] if key == "share_pct_with_skill" else truth[y]["postings"])
        and res[y][1] == truth[y]["ai_postings"] and abs(res[y][2] - truth[y][key]) < 1e-9 for y in truth)


def mutate(code_dir, file, *pairs):
    d = tempfile.mkdtemp()
    for f in os.listdir(code_dir):
        if f.endswith(".py") or f.endswith(".json"):
            shutil.copy(os.path.join(code_dir, f), d)
    s = open(os.path.join(d, file)).read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        if old not in s:
            raise SystemExit(f"test error: the line to change is not in {file}: {old}")
        s = s.replace(old, new)
    open(os.path.join(d, file), "w").write(s)
    return d


def main(pdf, checks_file=None):
    rows = read_table_c1(pdf)
    check("table A C.1: rows", len(rows) == 210, len(rows), 210)
    check("table A C.1: categories generic or specific", {r["category"] for r in rows} == {"generic", "specific"})
    check("table A C.1: seven clusters", len({r["cluster"] for r in rows}) == 7, len({r["cluster"] for r in rows}), 7)

    inputs = tempfile.mkdtemp()
    truth = build(pdf, inputs)
    st = json.load(open(os.path.join(CODE, "settings.json")))
    code = os.path.abspath(CODE)

    res = run(code, inputs, st)
    for y in sorted(truth):
        r = res.get(y, [None, None, None]) if "error" not in res else [None] * 3
        check(f"default settings, {y}: share in percent (ours, planted)", r[2] is not None and abs(r[2] - truth[y]["share_pct"]) < 1e-9,
              None if r[2] is None else round(r[2], 4), round(truth[y]["share_pct"], 4))
    check("default settings: postings and AI postings, every year", same(res, truth, "share_pct"))

    s2 = dict(st, denominator="with_skill")
    check("switch denominator=with_skill gives the planted share", same(run(code, inputs, s2), truth, "share_pct_with_skill"))
    s3 = dict(st, year_share="mean_of_months")
    r3 = run(code, inputs, s3)
    check("switch year_share=mean_of_months gives the planted share", "error" not in r3 and all(
        abs(r3[y][2] - truth[y]["share_pct_mean_of_months"]) < 1e-9 for y in truth))

    planted = {
        "one generic skill enough": (code, dict(st, min_generic=1)),
        "denominator = postings with a skill": (code, s2),
        "postings of November and December 2022 kept": (code, dict(st, last_day="2022-12-31")),
        "substring match of skill names": (code, dict(st, match="substring")),
        "repeated posting id counted twice": (mutate(code, "flag.py", "p = p[~dup]", "pass"), dict(st)),
        "generic and specific swapped": (mutate(code, "flag.py", '(n["generic"] >= st["min_generic"]) | (n["specific"] >= st["min_specific"])',
                                                '(n["specific"] >= st["min_generic"]) | (n["generic"] >= st["min_specific"])'), dict(st)),
        "a name listed twice in the table counted as two generic skills": (mutate(code, "flag.py",
            ".drop_duplicates()  # a name", '.drop_duplicates(); h = pd.concat([h, h[h["name"] == "soft computing"]])  # a name',
            '["name"].nunique()', '["name"].size()'), dict(st)),
        "31 October 2022 dropped (last day taken as exclusive)": (mutate(code, "flag.py", '(d <= pd.Timestamp(st["last_day"]))',
                                                                         '(d < pd.Timestamp(st["last_day"]))'), dict(st)),
        "a name repeated in one posting counted twice": (mutate(code, "flag.py", '["name"].nunique()', '["name"].size()',
                                                                ".drop_duplicates()  # a name", "  # a name"), dict(st)),
    }
    for name, (cd, s) in planted.items():
        r = run(cd, inputs, copy.deepcopy(s))
        caught = "error" not in r and not same(r, truth, "share_pct")  # a crash is not a catch
        shown = r["error"] if "error" in r else ("2022 share " + str(round(r["2022"][2], 4)) if caught else "same as planted")
        check(f"planted error caught: {name}", caught, shown, "must differ from " + str(round(truth["2022"]["share_pct"], 4)))

    r = run(code, os.path.join(inputs, "nothing"), st)
    check("missing inputs folder stops with a message", "error" in r and "STOP" in r["error"])
    s4 = dict(st, posting_cols={"job_id": "JobID", "date": "POSTED"})
    r = run(code, inputs, s4)
    check("wrong column name stops with a message", "error" in r and "STOP" in r["error"])

    text = "\n".join(lines) + f"\n\n{len(lines) - fails} of {len(lines)} checks passed\n"
    print(text)
    if checks_file:
        open(checks_file, "w").write("result\tcheck\tours\ttarget\n" + text)
    return fails


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 0)
