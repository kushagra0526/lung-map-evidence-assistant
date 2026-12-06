"""Score verifier output against the human-curated gold labels."""
from collections import Counter

GOLD_TO_VERDICT = {"correct": "supports", "incorrect": "does_not_support", "partial": "partial"}
CLASSES = ["supports", "partial", "does_not_support"]


def confusion(rows):
    """rows: dicts with gold label ('label') and 'verdict'. Returns {(gold_verdict, predicted): n}."""
    return Counter((GOLD_TO_VERDICT[r["label"]], r["verdict"]) for r in rows)


def prf(rows, cls="does_not_support"):
    """Precision/recall/F1 for one class (default: the 'incorrect' class curators care about)."""
    c = confusion(rows)
    tp = c[(cls, cls)]
    pred = sum(n for (g, p), n in c.items() if p == cls)
    gold = sum(n for (g, p), n in c.items() if g == cls)
    p, r = (tp / pred if pred else 0.0), (tp / gold if gold else 0.0)
    return {"precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0,
            "tp": tp, "predicted": pred, "gold": gold}


def accuracy(rows):
    c = confusion(rows)
    return sum(n for (g, p), n in c.items() if g == p) / max(1, sum(c.values()))


def by_error_tag(rows):
    """Recall on gold-incorrect items, split by curator error tag (the failure types)."""
    t = {}
    for r in rows:
        if r["label"] != "incorrect":
            continue
        for tag in set(r["tags"]) or {"untagged"}:
            hit, n = t.get(tag, (0, 0))
            t[tag] = (hit + (r["verdict"] == "does_not_support"), n + 1)
    return t


def balanced_accuracy(rows):
    """Mean per-class recall over the classes present in the gold labels."""
    c = confusion(rows)
    rec = []
    for cls in CLASSES:
        gold = sum(n for (g, _), n in c.items() if g == cls)
        if gold:
            rec.append(c[(cls, cls)] / gold)
    return sum(rec) / len(rec) if rec else 0.0


REL = r"activat|inhibit|bind|phosphorylat|interact|regulat|induc|suppress|increas|decreas|upregulat|downregulat|ubiquitin|complex|target|block|mediat|promot|reduc"
HEDGE = r"\b(may|might|could|suggest\w*|potential\w*|whether|hypothes\w+|putative|likely)\b"


def keyword_baseline(item):
    """Naive rules: supports if both entities and a relation word occur; partial if hedged; else does_not_support."""
    import re
    t = re.sub(r"[^a-z0-9 ]", "", item["text"].lower())
    if not all(re.sub(r"[^a-z0-9]", "", a.lower()) in t.replace(" ", "") for a in item["agents"]):
        return "does_not_support"
    if not re.search(REL, t):
        return "does_not_support"
    return "partial" if re.search(HEDGE, item["text"], re.I) else "supports"


def split_of(stmt_hash, test_fraction=0.5):
    """Deterministic dev/test split by statement hash, so one statement never spans both sets."""
    import hashlib
    h = int(hashlib.sha1(str(stmt_hash).encode()).hexdigest(), 16) % 1000
    return "test" if h < test_fraction * 1000 else "dev"
