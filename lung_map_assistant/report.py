"""Curation notes: check NSCLC map interactions against EMMAA luad evidence."""
import json
import random
import re
from pathlib import Path

from . import nsclc
from .verifier import verify

STMTS = Path("cache/big/luad_stmts.json")
STMTS_URL = "https://emmaa.s3.amazonaws.com/assembled/luad/latest_statements_luad.json"
PM = "https://pubmed.ncbi.nlm.nih.gov/"
HGNC = {}  # map species name -> official HGNC symbol, filled in main()
norm = lambda s: re.sub(r"[^A-Z0-9]", "", (HGNC.get(s) or s).upper())


def agents(st):
    out = []
    for k in ("subj", "enz", "agent", "members", "obj", "sub"):
        v = st.get(k)
        out += v if isinstance(v, list) else [v] if v else []
    return [a["name"] for a in out if a]


def index_by_pair(stmts):
    idx = {}
    for st in stmts:
        names = sorted({norm(n) for n in agents(st)})
        if len(names) == 2:
            idx.setdefault(tuple(names), []).append(st)
    return idx


def pick_interactions(reactions, idx, n=5, seed=0):
    """Simple 1->1 signed edges whose gene pair has >=1 EMMAA statements and a PMID in the map."""
    ok = [r for r in reactions if r["type"].removeprefix("UNKNOWN_") in ("POSITIVE_INFLUENCE", "NEGATIVE_INFLUENCE")
          and len(r["reactants"]) == len(r["products"]) == 1 and r["pmids"]
          and len(idx.get(tuple(sorted({norm(r["reactants"][0]), norm(r["products"][0])})), [])) >= 1]
    return random.Random(seed).sample(ok, min(n, len(ok)))


def pick_evidence(statements, k=6):
    """Highest-belief statements first, one evidence per PMID, up to k."""
    seen, out = set(), []
    for st in sorted(statements, key=lambda s: -s.get("belief", 0)):
        for ev in st["evidence"]:
            if ev.get("pmid") and ev["pmid"] not in seen and len(ev.get("text", "")) > 40:
                seen.add(ev["pmid"])
                out.append({"emmaa": f"{st['type']}({', '.join(agents(st))})", "belief": st.get("belief"),
                            "pmid": ev["pmid"], "text": ev["text"]})
                break
        if len(out) >= k:
            break
    return out


def build_note(r, idx):
    claim = nsclc.describe(r)
    pair = tuple(sorted({norm(r["reactants"][0]), norm(r["products"][0])}))
    evs = pick_evidence(idx[pair])
    for e in evs:
        e.update(verify({"claim": f"{claim} (as drawn in the NSCLC disease map)", "pmid": e["pmid"], "text": e["text"]}))
    v = {e["verdict"] for e in evs}
    verdict = ("Mixed: supporting and contradicting evidence" if {"supports", "does_not_support"} <= v
               else "Supported by retrieved evidence" if "supports" in v
               else "Partially supported" if "partial" in v
               else "Not supported by retrieved evidence")
    return {"reaction": r["id"], "claim": claim, "map_pmids": r["pmids"], "evidence": evs, "verdict": verdict}


def render(note):
    link = lambda p: f"[PMID {p}]({PM}{p}/)"
    sec = lambda title, v: [f"**{title}**"] + ([f"- {link(e['pmid'])} ({e['emmaa']}, belief {e['belief']}): \"{e['text']}\"  \n  _Model: {e['reason']}_"
                                               for e in note["evidence"] if e["verdict"] in v] or ["- none retrieved"]) + [""]
    return "\n".join([f"### Reaction {note['reaction']}: {note['claim']}", "",
                      f"**Cited in the map:** {', '.join(link(p) for p in note['map_pmids'])}", "",
                      *sec("Supporting evidence (EMMAA luad)", {"supports"}),
                      *sec("Partial / weaker evidence", {"partial"}),
                      *sec("Contradicting or non-supporting evidence", {"does_not_support"}),
                      f"**Suggested verdict:** {note['verdict']}. _Draft for curator review; a human decides._", ""])


def main():
    reactions = nsclc.load("data/NSCLC.xml")
    HGNC.update(nsclc.hgnc_symbols({n for r in reactions for n in r["reactants"] + r["products"]}))
    idx = index_by_pair(json.loads(STMTS.read_text(encoding="utf-8")))
    notes = [build_note(r, idx) for r in pick_interactions(reactions, idx)]
    Path("results").mkdir(exist_ok=True)
    Path("results/curation_reports.json").write_text(json.dumps(notes, indent=1), encoding="utf-8")
    Path("results/curation_reports.md").write_text("# Example curation notes (NSCLC map x EMMAA luad)\n\n"
                                                   + "\n".join(render(n) for n in notes), encoding="utf-8")
    print(f"wrote {len(notes)} notes")
