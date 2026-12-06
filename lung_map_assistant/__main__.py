"""python -m lung_map_assistant <command>

  fetch                       NSCLC map + 50 MB luad statements (for the notes)
  split                       data/gold_all.json -> data/dev.json, data/test.json
  run <split> <v1|v2> <votes> verify every item; writes results/<split>_<version>_<votes>vote.json
  eval <split> <run.json ...> baselines + runs side by side (markdown table)
  report [votes]              curation notes for 5 NSCLC interactions
"""
import json
import sys
from pathlib import Path

import requests

from . import nsclc, report, scoring, verifier

R = Path("results")
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
dump = lambda p, o: Path(p).write_text(json.dumps(o, indent=1), encoding="utf-8")


def fetch():
    Path("data").mkdir(exist_ok=True)
    if not Path("data/NSCLC.xml").exists():
        Path("data/NSCLC.xml").write_bytes(requests.get(nsclc.URL, timeout=120).content)
    Path("cache/big").mkdir(parents=True, exist_ok=True)
    if not report.STMTS.exists():
        with requests.get(report.STMTS_URL, stream=True, timeout=120) as r, open(report.STMTS, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    print("gold set: python -m lung_map_assistant.emmaa --all  (slow; data/gold_all.json is committed)")


def split():
    gold = [g for g in load("data/gold_all.json") if g["text"].strip()]
    for name in ("dev", "test"):
        part = [g for g in gold if scoring.split_of(g["stmt_hash"]) == name]
        dump(f"data/{name}.json", part)
        print(name, len(part), {k: sum(g["label"] == k for g in part) for k in ("correct", "partial", "incorrect")})


def run(sp, version, votes):
    items = load(f"data/{sp}.json")
    out = R / f"{sp}_{version}_{votes}vote.json"
    if sp == "test" and out.exists():
        sys.exit(f"{out} exists: the held-out test set is run once per configuration")
    rows = []
    for i, g in enumerate(items, 1):
        rows.append({**g, **verifier.verify(g, version=version, votes=int(votes))})
        print(f"\r{i}/{len(items)}", end="", flush=True)
    R.mkdir(exist_ok=True)
    dump(out, rows)
    print("\nwrote", out)


def summarize(name, rows):
    scored = [r for r in rows if r["verdict"] != "error"]
    p = scoring.prf(scored)
    return {"name": name, "n": len(rows), "errors": len(rows) - len(scored), "acc": scoring.accuracy(scored),
            "bal_acc": scoring.balanced_accuracy(scored), "P": p["precision"], "R": p["recall"], "F1": p["f1"],
            "confusion": scoring.confusion(scored),
            "tok": sum(r.get("in", 0) + r.get("out", 0) for r in rows) / max(1, len(rows))}


def evaluate(sp, files):
    items = load(f"data/{sp}.json")
    table = [summarize("always supports", [{**g, "verdict": "supports"} for g in items]),
             summarize("keyword baseline", [{**g, "verdict": scoring.keyword_baseline(g)} for g in items])]
    table += [summarize(Path(f).stem.removeprefix(sp + "_"), load(f)) for f in files]
    lines = [f"| run ({sp}, n={len(items)}) | accuracy | balanced acc | incorrect P | incorrect R | incorrect F1 | tokens/item |",
             "|---|---|---|---|---|---|---|"]
    lines += [f"| {t['name']} | {t['acc']:.3f} | {t['bal_acc']:.3f} | {t['P']:.3f} | {t['R']:.3f} | {t['F1']:.3f} | {t['tok']:.0f} |"
              for t in table]
    for t in table:
        c = t["confusion"]
        lines += ["", f"Confusion, {t['name']} (rows gold, columns predicted; errors excluded: {t['errors']})", "",
                  "| gold / predicted | supports | partial | does_not_support |", "|---|---|---|---|"]
        lines += [f"| {g} | " + " | ".join(str(c[(g, p)]) for p in scoring.CLASSES) + " |" for g in scoring.CLASSES]
    text = "\n".join(lines)
    R.mkdir(exist_ok=True)
    (R / f"table_{sp}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"fetch": lambda: fetch(), "split": lambda: split(), "run": lambda: run(*a[1:4]),
            "eval": lambda: evaluate(a[1], a[2:]), "report": lambda: report.main(int(a[1]) if len(a) > 1 else 1)}
    if not a or a[0] not in cmds or (a[0] == "run" and len(a) != 4) or (a[0] == "eval" and len(a) < 3):
        sys.exit(__doc__)
    cmds[a[0]]()
