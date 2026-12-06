"""python -m lung_map_assistant {fetch|verify|eval|report}"""
import json
import sys
from pathlib import Path

import requests

from . import emmaa, nsclc, report, scoring, verifier

R = Path("results")


def fetch():
    Path("data").mkdir(exist_ok=True)
    if not Path("data/NSCLC.xml").exists():
        Path("data/NSCLC.xml").write_bytes(requests.get(nsclc.URL, timeout=120).content)
    Path("data/gold.json").write_text(json.dumps(emmaa.build_gold(), indent=1), encoding="utf-8")
    Path("cache/big").mkdir(parents=True, exist_ok=True)
    if not report.STMTS.exists():  # 50 MB; only the report step needs it
        with requests.get(report.STMTS_URL, stream=True, timeout=120) as r, open(report.STMTS, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)


def verify():
    gold = json.loads(Path("data/gold.json").read_text(encoding="utf-8"))
    rows = []
    for i, g in enumerate(gold, 1):
        rows.append({**g, **verifier.verify(g)})
        print(f"\r{i}/{len(gold)}", end="", flush=True)
    R.mkdir(exist_ok=True)
    (R / "verdicts.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print()


def evaluate():
    rows = json.loads((R / "verdicts.json").read_text(encoding="utf-8"))
    scored = [r for r in rows if r["verdict"] != "error"]
    m = {"model": verifier.MODEL, "n": len(rows), "errors": len(rows) - len(scored),
         "accuracy": scoring.accuracy(scored), "incorrect_class": scoring.prf(scored),
         "confusion": {f"{g}|{p}": n for (g, p), n in scoring.confusion(scored).items()},
         "gold_counts": {k: sum(r["label"] == k for r in rows) for k in ("correct", "partial", "incorrect")},
         "recall_by_error_tag": {t: {"caught": h, "n": n} for t, (h, n) in scoring.by_error_tag(scored).items()},
         "tokens_per_item": {"in": sum(r["in"] for r in rows) / len(rows), "out": sum(r["out"] for r in rows) / len(rows)}}
    (R / "metrics.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    print(json.dumps(m, indent=1))


if __name__ == "__main__":
    cmds = {"fetch": fetch, "verify": verify, "eval": evaluate, "report": report.main}
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]]()
