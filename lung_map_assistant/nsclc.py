"""Parse the NSCLC CellDesigner/SBML map into plain interaction records."""
import re
import xml.etree.ElementTree as ET

NS = {"s": "http://www.sbml.org/sbml/level2/version4",
      "c": "http://www.sbml.org/2001/ns/celldesigner"}
URL = "https://raw.githubusercontent.com/gsb-sai/NSCLC/main/NSCLC_26_02_24_noerror_V4.xml"

# CellDesigner reaction types that are really signed edges between two species
EDGE_VERB = {
    "POSITIVE_INFLUENCE": "activates", "UNKNOWN_POSITIVE_INFLUENCE": "activates",
    "NEGATIVE_INFLUENCE": "inhibits", "UNKNOWN_NEGATIVE_INFLUENCE": "inhibits",
    "HETERODIMER_ASSOCIATION": "forms a complex with",
    "DISSOCIATION": "dissociates", "TRANSPORT": "is transported as",
}


def load(path):
    model = ET.parse(path).getroot().find("s:model", NS)
    names = {s.get("id"): s.get("name") for s in model.find("s:listOfSpecies", NS)}
    out = []
    for rx in model.find("s:listOfReactions", NS):
        def side(tag):
            e = rx.find(f"s:{tag}", NS)
            return [names[x.get("species")] for x in e] if e is not None else []
        mods = [(m.get("type"), names.get(m.get("modifiers"), m.get("modifiers")))
                for m in rx.iterfind(".//c:listOfModification/c:modification", NS)]
        rtype = rx.find("s:annotation/c:extension/c:reactionType", NS).text
        pmids = sorted(set(re.findall(r"pubmed:(\d+)", ET.tostring(rx, encoding="unicode"))))
        out.append({"id": rx.get("id"), "type": rtype, "reactants": side("listOfReactants"),
                    "products": side("listOfProducts"), "modifiers": mods, "pmids": pmids})
    return out


def describe(r):
    """One-line English description of the interaction, for prompts and reports."""
    a, b = " + ".join(r["reactants"]), " + ".join(r["products"])
    if r["type"] in EDGE_VERB:
        return f"{a} {EDGE_VERB[r['type']]} {b}"
    verb = f"{a} is converted to {b}"
    if r["modifiers"]:
        verb += " (" + ", ".join(f"{t.lower().replace('_', ' ')} by {m}" for t, m in r["modifiers"]) + ")"
    return verb


def _lookup(n):
    import time
    from urllib.parse import quote

    import requests
    for field in ("symbol", "alias_symbol", "prev_symbol"):
        time.sleep(0.3)  # 4 threads x ~3/s stays under HGNC's ~10 requests/s
        try:
            r = requests.get(f"https://rest.genenames.org/search/{field}/{quote(n, safe='')}",
                             headers={"Accept": "application/json"}, timeout=20)
            docs = r.json()["response"]["docs"] if r.ok else []
        except (requests.RequestException, ValueError):
            docs = []
        if len(docs) == 1:
            return docs[0]["symbol"]
    return None


def hgnc_symbols(names, cache="cache/hgnc.json"):
    """Map map-species names (aliases like 'PPAR-g') to official HGNC symbols; unique hits only."""
    import json
    from concurrent.futures import ThreadPoolExecutor
    from pathlib import Path
    f = Path(cache)
    known = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    todo = sorted(set(names) - set(known))
    with ThreadPoolExecutor(4) as ex:
        known.update(zip(todo, ex.map(_lookup, todo)))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(known, indent=1), encoding="utf-8")
    return known
