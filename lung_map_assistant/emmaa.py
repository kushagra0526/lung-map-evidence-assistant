"""Fetch EMMAA luad statements and human curations; build an evidence-level gold set."""
import json
import re
from pathlib import Path

import requests

BASE = "https://emmaa.indra.bio"
MODEL = "luad"
CACHE = Path("cache/emmaa")
PARTIAL_TAGS = {"act_vs_amt", "hypothesis"}  # same rule EMMAA uses for "partial"


def get(path):
    """GET a JSON endpoint, cached on disk so reruns are free."""
    f = CACHE / (re.sub(r"[^\w.-]", "_", path) + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    r = requests.get(BASE + path, timeout=120)
    r.raise_for_status()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(r.text, encoding="utf-8")
    return r.json()


def label_from_tags(tags):
    """EMMAA rule: any 'correct' -> correct; else only partial tags -> partial; else incorrect."""
    if "correct" in tags:
        return "correct"
    if tags and all(t in PARTIAL_TAGS for t in tags):
        return "partial"
    return "incorrect"


AGENT_KEYS = ("subj", "enz", "agent", "members", "obj", "sub")  # subject/enzyme first
EXTRA_KEYS = ("subj_activity", "obj_activity", "residue", "position")


def agent_names(stmt):
    out = []
    for k in AGENT_KEYS:
        v = stmt.get(k)
        out += [a.get("name", "?") for a in (v if isinstance(v, list) else [v] if v else [])]
    return out


def claim_text(stmt):
    """Readable claim, e.g. 'Phosphorylation(MAPK1, SMAD3) residue=S'."""
    extra = "".join(f" {k}={stmt[k]}" for k in EXTRA_KEYS if stmt.get(k))
    return f"{stmt['type']}({', '.join(agent_names(stmt))}){extra}"


def build_gold():
    date = get(f"/latest/stats_date/{MODEL}?date_format=date")["date"]
    cur = get(f"/latest/curated_statements/{MODEL}")
    stmt_label = {h: lab for lab in cur for h in cur[lab]}
    gold = []
    for h, slabel in stmt_label.items():
        st = get(f"/statements/from_hash/{MODEL}/{date}/{h}")["statements"][h]
        for ev in st["evidence"]:
            if not ev["num_curations"]:
                continue
            tags = [c["tag"] for c in get(f"/curation/list/{h}/{ev['source_hash']}")]
            raw = ev["original_json"]
            gold.append({
                "stmt_hash": h, "source_hash": ev["source_hash"],
                "claim": claim_text(st), "type": st["type"],
                "agents": agent_names(st),
                "pmid": ev.get("pmid"), "source_api": ev.get("source_api"),
                "text": raw.get("text", ""), "tags": tags,
                "label": label_from_tags(tags), "statement_label": slabel,
            })
    return gold


if __name__ == "__main__":
    gold = build_gold()
    Path("data").mkdir(exist_ok=True)
    Path("data/gold.json").write_text(json.dumps(gold, indent=1), encoding="utf-8")
    from collections import Counter
    print(len(gold), "curated evidence items", Counter(g["label"] for g in gold))
