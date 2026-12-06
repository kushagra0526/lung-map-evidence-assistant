"""Fetch EMMAA luad statements and human curations; build an evidence-level gold set."""
import hashlib
import json
import re
from pathlib import Path

import requests

BASE = "https://emmaa.indra.bio"
MODEL = "luad"
CACHE = Path("cache/emmaa")
PARTIAL_TAGS = {"act_vs_amt", "hypothesis"}  # same rule EMMAA uses for "partial"


def get(path, cache=True):
    """GET a JSON endpoint, cached on disk so reruns are free (cache=False for big statement dumps)."""
    f = CACHE / (re.sub(r"[^\w.-]", "_", path) + ".json")
    if cache and f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for attempt in range(3):
        try:
            r = requests.get(BASE + path, timeout=180)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 2:
                raise
    if cache:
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


def _items(model, date, h, slabel):
    st = get(f"/statements/from_hash/{model}/{date}/{h}", cache=False)["statements"][h]
    out = []
    for ev in st.get("evidence", []):
        if not ev["num_curations"]:
            continue
        tags = [c["tag"] for c in get(f"/curation/list/{h}/{ev['source_hash']}")]
        out.append({
            "model": model, "stmt_hash": h, "source_hash": ev["source_hash"],
            "claim": claim_text(st), "type": st["type"], "agents": agent_names(st),
            "pmid": ev.get("pmid"), "source_api": ev.get("source_api"),
            "text": ev["original_json"].get("text", ""), "tags": tags,
            "label": label_from_tags(tags), "statement_label": slabel})
    return out


def build_gold(models=(MODEL,), max_correct=None):
    """Evidence-level gold set across models, deduplicated on (statement, evidence)."""
    from concurrent.futures import ThreadPoolExecutor
    jobs, seen = [], set()
    for m in models:
        try:
            date = get(f"/latest/stats_date/{m}?date_format=date")["date"]
            cur = get(f"/latest/curated_statements/{m}")
        except (requests.RequestException, KeyError, ValueError):
            continue
        for lab in cur:
            hs = sorted(cur[lab], key=lambda h: hashlib.sha1(h.encode()).hexdigest())  # deterministic sample
            for h in hs[:max_correct] if lab == "correct" and max_correct else hs:
                if h not in seen:
                    seen.add(h)
                    jobs.append((m, date, h, lab))

    def run(j):
        try:
            return _items(*j)
        except (requests.RequestException, KeyError, ValueError):
            return []
    with ThreadPoolExecutor(6) as ex:
        res = [x for chunk in ex.map(run, jobs) for x in chunk]
    uniq = {(g["stmt_hash"], g["source_hash"]): g for g in res}
    return list(uniq.values())


if __name__ == "__main__":
    import sys
    from collections import Counter
    models = get("/metadata/models")["models"] if "--all" in sys.argv else (MODEL,)
    gold = build_gold(models, max_correct=25 if "--all" in sys.argv else None)  # all incorrect/partial, 25 correct per model
    out = "data/gold_all.json" if "--all" in sys.argv else "data/gold.json"
    Path("data").mkdir(exist_ok=True)
    Path(out).write_text(json.dumps(gold, indent=1), encoding="utf-8")
    print(len(gold), "curated evidence items", Counter(g["label"] for g in gold))
