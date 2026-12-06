"""PubMed abstracts via NCBI E-utilities, and sentence selection."""
import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
CACHE = Path("cache/pubmed")
_alnum = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())


def parse_abstracts(xml_text):
    """efetch XML -> {pmid: {'title', 'abstract'}}; empty abstract if the record has none."""
    out = {}
    for art in ET.fromstring(xml_text).iter("PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID")
        title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        parts = ["".join(a.itertext()) for a in art.iterfind(".//Abstract/AbstractText")]
        out[pmid] = {"title": title, "abstract": " ".join(p.strip() for p in parts if p.strip())}
    return out


def fetch_abstracts(pmids):
    """Cached on disk; one polite request per uncached batch."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "abstracts.json"
    known = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    todo = sorted(set(pmids) - set(known))
    if todo:
        time.sleep(0.4)  # NCBI allows 3 requests/s without an API key
        r = requests.get(EFETCH, params={"db": "pubmed", "id": ",".join(todo), "retmode": "xml",
                                         "tool": "lung-map-evidence-assistant"}, timeout=60)
        r.raise_for_status()
        known.update({p: {"title": "", "abstract": ""} for p in todo})  # PMIDs PubMed omits stay empty
        known.update(parse_abstracts(r.text))
        f.write_text(json.dumps(known), encoding="utf-8")
    return {p: known[p] for p in pmids}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text) if s.strip()]


def relevant_sentences(text, names_a, names_b, cap=3):
    """Sentences mentioning (any alias of) both entities, matched on alphanumerics only."""
    hit = lambda s, names: any(_alnum(n) and _alnum(n) in _alnum(s) for n in names)
    return [s for s in sentences(text) if hit(s, names_a) and hit(s, names_b)][:cap]
