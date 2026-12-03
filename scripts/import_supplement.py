#!/usr/bin/env python3
"""One-time import of the SAFE-T Zenodo supplement into the CSV files of this repo.

Usage:
    python3 scripts/import_supplement.py SUPPLEMENT_DIR REFERENCES_BIB

SUPPLEMENT_DIR is the unpacked Zenodo deposit (https://doi.org/10.5281/zenodo.22653393).
REFERENCES_BIB supplies titles, authors and venues for studies cited in the article.
After the import, data/*.csv is the source of truth: edit the CSVs, then run build_readme.py.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        start = m.end()
        depth, i = 1, start
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[start:i - 1]
        fields = {}
        for fm in re.finditer(r"(\w+)\s*=\s*", body):
            j = fm.end()
            if j >= len(body):
                continue
            if body[j] == "{":
                d, k = 1, j + 1
                while k < len(body) and d:
                    d += {"{": 1, "}": -1}.get(body[k], 0)
                    k += 1
                val = body[j + 1:k - 1]
            elif body[j] == '"':
                k = body.index('"', j + 1)
                val = body[j + 1:k]
            else:
                val = re.match(r"[^,\n]+", body[j:]).group(0)
            fields.setdefault(fm.group(1).lower(), val)
        entries[m.group(2)] = fields
    return entries


def clean(s):
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s or "")
    s = s.replace("{", "").replace("}", "").replace("--", "–")
    return re.sub(r"\s+", " ", s).strip()


def first_author(authors):
    a = clean(authors).split(" and ")[0].strip()
    if "," in a:
        last, first = [x.strip() for x in a.split(",", 1)]
        return f"{first} {last}".strip()
    return a


def main(sup, bibpath):
    em = json.load(open(os.path.join(sup, "audit/evidence_ledger/evidence_map.json")))
    fields = json.load(open(os.path.join(
        sup, "audit/revision_iotj_r1/intercoder/round4_fields/fields.json")))
    bib = parse_bib(open(bibpath, encoding="utf-8").read())

    ha = [s for s in em["sources"] if s["anchor_type"] == "HA"]
    ha_ids = {s["id"] for s in ha}
    links = []
    for c in em["cells"]:
        for b in c["basis"]:
            if b["source_id"] in ha_ids:
                links.append((b["source_id"], c["cell_id"], b["reach"]))

    by_src = {}
    for sid, cell, reach in links:
        by_src.setdefault(sid, {"targeted": [], "adjacent": []})[reach].append(cell)

    rows = []
    for s in ha:
        key = s["citation_key"]
        b = bib.get(key, {})
        title = s.get("title") or clean(b.get("title", "")) or s["name"]
        author = s.get("first_author") or (first_author(b["author"]) if b.get("author") else "")
        year = s.get("year") or b.get("year", "")
        venue = s.get("venue") or clean(b.get("journal") or b.get("booktitle") or b.get("publisher") or "")
        if not venue and b.get("eprint"):
            venue = "arXiv preprint"
        doi = s.get("doi") or b.get("doi", "")
        arxiv = s.get("arxiv_id") or ""
        if not arxiv:
            m = re.search(r"arxiv\.org/(?:abs|html|pdf)/(\d{4}\.\d{4,5})", s["url"])
            arxiv = m.group(1) if m else ""
        f = s["fields"]
        cells = by_src.get(s["id"], {"targeted": [], "adjacent": []})
        rows.append({
            "id": s["id"],
            "short_name": s["name"],
            "title": title,
            "first_author": author,
            "year": year,
            "venue": venue,
            "peer_reviewed": "yes" if s["peer_reviewed"] else "no",
            "url": s["url"],
            "doi": doi,
            "arxiv_id": arxiv,
            "citation_key": key,
            "cited_in_safe_t": "yes" if s["in_manuscript"] else "no",
            "eml": f.get("eml", ""),
            "data_setting": f.get("data_setting", ""),
            "real_device_data": f.get("real_device_data", ""),
            "fault_tests": ";".join(f.get("fault_families", [])),
            "direct_cells": ";".join(cells["targeted"]),
            "indirect_cells": ";".join(cells["adjacent"]),
            "setting": s.get("setting", ""),
            "finding": s.get("scope", ""),
        })
    rows.sort(key=lambda r: int(r["id"][1:]))
    write(os.path.join(DATA, "studies.csv"), rows)

    lk = fields["links"]
    out = []
    key_of = {s["id"]: s["citation_key"] for s in ha}
    for sid, cell, reach in links:
        x = lk.get(f"{key_of[sid]}|{cell}", {}) if reach == "targeted" else {}
        out.append({
            "study_id": sid,
            "cell": cell,
            "evidence": "direct" if reach == "targeted" else "indirect",
            "endpoint_type": x.get("subconstruct", "") if x.get("subconstruct") != "none_found" else "",
        })
    out.sort(key=lambda r: (int(r["study_id"][1:]), r["cell"]))
    write(os.path.join(DATA, "links.csv"), out)

    parts = {r["id"]: r["name"] for r in em["rows"]}
    cells = []
    for c in em["cells"]:
        r, dim = c["cell_id"].split("-", 1)
        cells.append({
            "cell": c["cell_id"], "agent_part": parts[r], "dimension": dim,
            "code": c["code"], "grade": c["grade"],
            "direct_studies": c["direct_total"],
            "direct_peer_reviewed": c["direct_peer_reviewed"],
            "measured": c["measured"], "not_established": c["not_established"],
        })
    write(os.path.join(DATA, "cells.csv"), cells)
    print(f"{len(rows)} studies, {len(out)} links, {len(cells)} cells")


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
