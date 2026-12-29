"""Read Annex Table A C.1 (Categorisation of AI skills) from the paper's PDF, by word positions.

Three columns: Skill, AI Skill Cluster, Category (generic or specific). The table starts below its header row on the page that
holds "Table A C.1." and ends at the line that starts with "Note:". A row is split into skill and cluster by the seven cluster
names, read from the sentence on page 26 that lists them. The list is never typed here.
The approach (words grouped into lines by position) follows the public build of row 349 of the census
(repository improve-349-demand-ai-skills-code, code/table_a1.py).
"""
import os
import re
import sys

import fitz  # PyMuPDF


def norm(s):
    """Case and spaces ignored."""
    return re.sub(r"\s+", " ", str(s)).strip().casefold()


def _lines(words, ytol=3.0):
    lines = []
    for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if lines and abs(lines[-1][0] - w[1]) <= ytol:
            lines[-1][1].append(w)
        else:
            lines.append([w[1], [w]])
    return lines


def read_clusters(doc):
    """The seven skill clusters, from the sentence on page 26: 'into the following seven skill clusters: A, B, ... and G ('."""
    text = " ".join(" ".join(p.get_text().split()) for p in doc)
    m = re.search(r"into the following seven skill clusters: (.+?) \(Annex Table", text)
    if not m:
        sys.exit("STOP: the sentence that names the seven skill clusters was not found")
    parts = re.split(r", | and ", m.group(1))
    if len(parts) != 7:
        sys.exit(f"STOP: expected seven skill clusters, read {len(parts)}: {parts}")
    return sorted(parts, key=len, reverse=True)


def read_table_c1(pdf_path):
    if not os.path.isfile(pdf_path):
        sys.exit("STOP: the paper's PDF is missing: " + pdf_path + ". Download it from the OECD page of the paper, "
                 "https://doi.org/10.1787/7c691b9a-en, and save it under this name.")
    doc = fitz.open(pdf_path)
    start = [i for i, p in enumerate(doc) if "Table A C.1." in p.get_text() and "Category" in p.get_text()]  # not the list of tables
    if not start:
        sys.exit("STOP: no page with 'Table A C.1.' in " + pdf_path)
    clusters = read_clusters(doc)
    rows, header_seen, done = [], False, False
    for p in range(start[0], len(doc)):
        for y, ws in _lines(doc[p].get_text("words")):
            t = [w[4] for w in sorted(ws, key=lambda w: w[0])]
            if not header_seen:
                header_seen = t == ["Skill", "AI", "Skill", "Cluster", "Category"]
                continue
            if t and t[0].startswith("Note:"):
                done = True
                break
            if len(t) < 3 or t[-1] not in ("generic", "specific"):
                continue  # running head, page number
            body = " ".join(t[:-1])
            hit = [c for c in clusters if body.endswith(" " + c)]
            if len(hit) != 1:
                sys.exit(f"STOP: row of Table A C.1 on page {p + 1} does not end in exactly one of the seven clusters: {body}")
            rows.append({"skill": body[: -len(hit[0]) - 1], "cluster": hit[0], "category": t[-1], "page": p + 1})
        if done:
            break
        if not header_seen:
            sys.exit(f"STOP: header row of Table A C.1 not found on page {p + 1}")
    if not done:
        sys.exit("STOP: the note under Table A C.1 was not found; the table may not have been read to its end")
    return rows
