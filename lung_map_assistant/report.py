"""Curation notes: check NSCLC map interactions against EMMAA luad evidence and the abstracts the map cites."""
import json
import random
import re
from pathlib import Path

from . import nsclc, pubmed
from .verifier import verify

STMTS = Path("cache/big/luad_stmts.json")
STMTS_URL = "https://emmaa.s3.amazonaws.com/assembled/luad/latest_statements_luad.json"
PM = "https://pubmed.ncbi.nlm.nih.gov/"
HGNC = {}  # map species name -> official HGNC symbol, filled in main()
norm = lambda s: re.sub(r"[^A-Z0-9]", "", (HGNC.get(s) or s).upper())
POSITIVE, NEGATIVE = {"Activation", "IncreaseAmount"}, {"Inhibition", "DecreaseAmount"}
DIRECTED = POSITIVE | NEGATIVE | {"Phosphorylation", "Dephosphorylation", "Ubiquitination", "Deubiquitination"}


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


def pair_key(r):
    return tuple(sorted({norm(r["reactants"][0]), norm(r["products"][0])}))


def pick_interactions(reactions, idx, n=5, seed=0):
    """Simple 1->1 signed edges whose gene pair has >=1 EMMAA statement and a PMID in the map."""
    ok = [r for r in reactions if r["type"].removeprefix("UNKNOWN_") in ("POSITIVE_INFLUENCE", "NEGATIVE_INFLUENCE")
          and len(r["reactants"]) == len(r["products"]) == 1 and r["pmids"] and idx.get(pair_key(r))]
    return random.Random(seed).sample(ok, min(n, len(ok)))


def direction_check(r, st):
    """Rule check of an EMMAA statement against the map edge A->B. Returns a reason string if it clearly conflicts."""
    if st["type"] not in DIRECTED:
        return None
    names = [norm(n) for n in agents(st)]
    if names and names[0] != norm(r["reactants"][0]):
        return f"Rule check: reversed direction (EMMAA has {names[0]} as the subject, the map has {norm(r['reactants'][0])})"
    positive = r["type"].removeprefix("UNKNOWN_") == "POSITIVE_INFLUENCE"
    if (st["type"] in NEGATIVE and positive) or (st["type"] in POSITIVE and not positive):
        return f"Rule check: opposite sign ({st['type']} versus a map edge that {'activates' if positive else 'inhibits'})"
    return None


def pick_evidence(r, statements, k=6):
    """Highest-belief statements first, one evidence per PMID, up to k. Rule-flagged ones are kept but marked."""
    seen, out = set(), []
    for st in sorted(statements, key=lambda s: -s.get("belief", 0)):
        for ev in st["evidence"]:
            if ev.get("pmid") and ev["pmid"] not in seen and len(ev.get("text", "")) > 40:
                seen.add(ev["pmid"])
                out.append({"source": "EMMAA", "emmaa": f"{st['type']}({', '.join(agents(st))})", "belief": st.get("belief"),
                            "pmid": ev["pmid"], "text": ev["text"], "rule": direction_check(r, st)})
                break
        if len(out) >= k:
            break
    return out


def abstract_evidence(r, cap_per_abstract=2):
    """Sentences from the abstracts of the PMIDs the map itself cites that mention both entities."""
    a, b = r["reactants"][0], r["products"][0]
    names = lambda x: {x, HGNC.get(x) or x}
    out = []
    for pmid, rec in pubmed.fetch_abstracts(r["pmids"]).items():
        for s in pubmed.relevant_sentences(rec["abstract"], names(a), names(b), cap_per_abstract):
            out.append({"source": "map-cited abstract", "pmid": pmid, "text": s, "rule": None})
    return out


def build_note(r, idx, votes=1):
    claim = nsclc.describe(r)
    agent_names = [HGNC.get(r["reactants"][0]) or r["reactants"][0], HGNC.get(r["products"][0]) or r["products"][0]]
    evs = pick_evidence(r, idx[pair_key(r)]) + abstract_evidence(r)
    for e in evs:
        if e["rule"]:
            e.update(verdict="does_not_support", reason=e["rule"], **{"in": 0, "out": 0})
        else:
            e.update(verify({"claim": f"{claim} (as drawn in the NSCLC disease map)", "agents": agent_names,
                             "pmid": e["pmid"], "text": e["text"]}, version="v2", votes=votes))
    v = {e["verdict"] for e in evs}
    verdict = ("Mixed: supporting and contradicting evidence" if {"supports", "does_not_support"} <= v
               else "Supported by retrieved evidence" if "supports" in v
               else "Partially supported" if "partial" in v
               else "Not supported by retrieved evidence")
    return {"reaction": r["id"], "claim": claim, "map_pmids": r["pmids"], "evidence": evs, "verdict": verdict}


def render(note):
    link = lambda p: f"[PMID {p}]({PM}{p}/)"
    label = lambda e: f"{e['emmaa']}, belief {e['belief']:.2f}" if e["source"] == "EMMAA" else "map-cited abstract"
    sec = lambda title, v: [f"**{title}**"] + ([f"- {link(e['pmid'])} ({label(e)}): \"{e['text']}\"  \n  _{e['reason']}_"
                                               for e in note["evidence"] if e["verdict"] in v] or ["- none retrieved"]) + [""]
    return "\n".join([f"### Reaction {note['reaction']}: {note['claim']}", "",
                      f"**Cited in the map:** {', '.join(link(p) for p in note['map_pmids'])}", "",
                      *sec("Supporting evidence", {"supports"}),
                      *sec("Partial / weaker evidence", {"partial"}),
                      *sec("Contradicting or non-supporting evidence", {"does_not_support"}),
                      f"**Suggested verdict:** {note['verdict']}. _Draft for curator review; a human decides._", ""])


def main(votes=1):
    reactions = nsclc.load("data/NSCLC.xml")
    HGNC.update(nsclc.hgnc_symbols({n for r in reactions for n in r["reactants"] + r["products"]}))
    idx = index_by_pair(json.loads(STMTS.read_text(encoding="utf-8")))
    notes = [build_note(r, idx, votes) for r in pick_interactions(reactions, idx)]
    Path("results").mkdir(exist_ok=True)
    Path("results/curation_reports.json").write_text(json.dumps(notes, indent=1), encoding="utf-8")
    Path("results/curation_reports.md").write_text("# Example curation notes (NSCLC map x EMMAA luad)\n\n"
                                                   + "\n".join(render(n) for n in notes), encoding="utf-8")
    print(f"wrote {len(notes)} notes")
