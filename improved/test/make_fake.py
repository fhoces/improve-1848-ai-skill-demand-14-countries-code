"""Made-up vendor files for the tests, shaped as the paper describes the US data: one posting per row with an id and a posting
date (1 January 2019 to past 31 October 2022), skills as rows (posting id, skill name), several files per folder, blanks.

Each posting gets a planted type whose AI status under the paper's rule is known, so the true shares are known without the
build's code. Usage: python3 test/make_fake.py <paper.pdf> <folder>   (writes postings/, skills/, paper.pdf and truth.json)
"""
import calendar
import collections
import json
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from table_c1 import read_table_c1  # noqa: E402

ORDINARY = ["Communication", "Microsoft Excel", "Customer Service", "Python (Programming Language)", "SQL (Programming Language)",
            "Project Management", "Data Analysis", "Sales", "Nursing", "Scheduling", "Statistics", "Teamwork"]

# type: (share of postings, AI under the paper's rule?)
TYPES = {
    "no_skill": (0.10, False),
    "ordinary": (0.874, False),
    "one_generic": (0.012, False),           # one generic skill only
    "same_generic_twice": (0.003, False),    # one generic skill tagged twice
    "decoy": (0.003, False),                 # one generic + a non-list name that contains a generic name
    "two_generic": (0.003, True),
    "one_specific": (0.004, True),
    "generic_specific": (0.001, True),
    "listed_twice": (0.001, False),       # only a generic name that the table lists twice (in two clusters)
}


def build(pdf, folder, seed=1848, n=48000):
    rnd = random.Random(seed)
    rows = read_table_c1(pdf)
    gen = sorted({r["skill"] for r in rows if r["category"] == "generic"})
    spe = sorted({r["skill"] for r in rows if r["category"] == "specific"})
    twice = sorted(k for k, v in collections.Counter(r["skill"] for r in rows if r["category"] == "generic").items() if v > 1)
    decoy_base = [g for g in gen if len(g.split()) <= 2]
    os.makedirs(os.path.join(folder, "postings"), exist_ok=True)
    os.makedirs(os.path.join(folder, "skills"), exist_ok=True)
    shutil.copy(pdf, os.path.join(folder, "paper.pdf"))

    names, weights = zip(*[(k, v[0]) for k, v in TYPES.items()])
    posts, skills = [], []
    truth = {}  # (year, month) -> [postings, ai]
    for i in range(n):
        jid = f"{rnd.randrange(10**11, 10**12)}{i:06d}"
        y = rnd.choice([2019, 2020, 2021, 2022])
        m = rnd.randint(1, 12)
        d = rnd.randint(1, calendar.monthrange(y, m)[1])  # every day, 31 October 2022 included
        t = rnd.choices(names, weights)[0]
        if y == 2022 and m >= 11 and rnd.random() < 0.3:
            t = "one_specific"  # late 2022 heavy in AI: keeping it must change the share
        if y == 2021 and t == "ordinary" and rnd.random() < 0.002:
            t = "two_generic"  # the share differs across years
        ai = TYPES[t][1]
        date = f"{y}-{m:02d}-{d:02d}"
        posts.append([jid, date, rnd.choice(["Acme Corp", "", "Globex", "Initech"]), rnd.choice(["Analyst", "Nurse", "Engineer"])])
        sk = []
        if t != "no_skill":
            sk += rnd.sample(ORDINARY, rnd.randint(1, 4))
        if t == "one_generic":
            sk.append(rnd.choice(gen))
        elif t == "same_generic_twice":
            g = rnd.choice(gen)
            sk += [g, g.upper()]  # case differs: still the same skill
        elif t == "decoy":
            sk += [rnd.choice(gen), rnd.choice(decoy_base) + " Ethics"]
        elif t == "two_generic":
            sk += rnd.sample(gen, 2)
        elif t == "one_specific":
            sk.append(rnd.choice(spe).lower())  # case differs from the table
        elif t == "listed_twice":
            sk.append(rnd.choice(twice))
        elif t == "generic_specific":
            sk += [rnd.choice(gen), rnd.choice(spe)]
        skills += [[jid, s] for s in sk]
        if y < 2022 or m <= 10:
            k = f"{y}-{m:02d}"
            truth.setdefault(k, [0, 0, 0])
            truth[k][0] += 1
            truth[k][1] += int(ai)
            truth[k][2] += int(t != "no_skill")
        if ai and rnd.random() < 0.15:
            posts.append(posts[-1][:])  # a repeated posting id (the vendor should have removed it)
            skills += [[jid, s] for s in sk]
    for _ in range(40):  # postings with a blank date, and skill rows with no posting
        posts.append([f"9{rnd.randrange(10**11)}", "", "Acme Corp", "Analyst"])
        skills.append([f"8{rnd.randrange(10**11)}", rnd.choice(spe)])
    rnd.shuffle(posts)
    for part in range(3):
        with open(os.path.join(folder, "postings", f"postings_{part + 1}.tsv"), "w") as f:
            f.write("ID\tPOSTED\tCOMPANY_NAME\tTITLE_NAME\n")
            f.writelines("\t".join(r) + "\n" for r in posts[part::3])
        with open(os.path.join(folder, "skills", f"skills_{part + 1}.tsv"), "w") as f:
            f.write("ID\tSKILLS_NAME\n")
            f.writelines("\t".join(r) + "\n" for r in skills[part::3])
    out = {}
    for y in (2019, 2020, 2021, 2022):
        ks = [k for k in truth if k.startswith(str(y))]
        p, a, w = (sum(truth[k][j] for k in ks) for j in range(3))
        out[str(y)] = {"postings": p, "ai_postings": a, "with_skill": w, "share_pct": 100 * a / p,
                       "share_pct_with_skill": 100 * a / w,
                       "share_pct_mean_of_months": 100 * sum(truth[k][1] / truth[k][0] for k in ks) / len(ks)}
    json.dump(out, open(os.path.join(folder, "truth.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1], sys.argv[2]), indent=1))
