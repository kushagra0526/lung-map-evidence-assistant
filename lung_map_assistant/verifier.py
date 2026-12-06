"""Ask Gemini whether an evidence sentence supports a claimed interaction."""
import hashlib
import json
import os
import re
import time
from collections import Counter
from pathlib import Path

import requests

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
CACHE = Path("cache/llm")
MIN_INTERVAL = float(os.environ.get("GEMINI_MIN_INTERVAL", "5"))  # s between calls; free tier is ~15 req/min
VERDICTS = ("supports", "does_not_support", "partial")
_last_call = 0.0

PROMPT_V1 = """You are helping a biocurator check a machine-extracted statement against its evidence sentence.

Claim (INDRA-style, subject first): {claim}
Evidence sentence (from PubMed {pmid}): "{text}"

Decide using ONLY the sentence:
- supports: the sentence directly states the claimed interaction between exactly these entities, with the claimed type and direction.
- partial: the sentence supports a related but weaker or different claim (e.g. only a hypothesis, activity vs. amount, wrong residue, association instead of regulation).
- does_not_support: the entities are mis-identified, the relation is absent, reversed or negated, or the sentence is only background.
Answer as JSON: {{"verdict": "supports|does_not_support|partial", "reason": "<one short sentence>"}}"""

PROMPT_V2 = """You are helping a biocurator check a machine-extracted statement against its evidence sentence.

Claim (INDRA-style, subject first, so the subject acts on the object): {claim}
Evidence sentence (from PubMed {pmid}): "{text}"
{cues}
Work through these checks in order and stop at the first that fires. Use ONLY the sentence.
1. Entities: both claimed entities (or well-known synonyms or family members) must be what the sentence is about. If one is missing, or is really something else (a different gene, a drug, a tag or domain such as ECD), answer does_not_support.
2. Co-mention: two entities merely listed together (co-mutation, co-expression, "A and B were associated with outcome") with no stated interaction between them: does_not_support.
3. Fusion: "A-B fusion" or a fusion gene is not a physical complex of the two proteins: does_not_support for Complex claims.
4. Direction: if the sentence says the object acts on the subject (reversed), does_not_support.
5. Negation and polarity: negated ("did not", "no effect", "failed to") or the opposite effect (activation vs inhibition, increase vs decrease): does_not_support.
6. Activity vs amount: the claim is Activation or Inhibition of an activity, but the sentence only says the amount, expression, production, secretion or number of the object goes up or down (or the claim is IncreaseAmount/DecreaseAmount but the sentence is about activation of its activity): partial.
7. Hedging: "may", "might", "could", "suggest", "potential", "whether", "hypothesize", or a stated aim or prediction rather than a finding: partial.
8. Context: if the sentence is clearly about a non-human system or an unrelated disease, say so in the reason and answer partial.
9. Otherwise, if the sentence directly states the claimed interaction with the claimed type and direction: supports. When unsure between supports and a weaker label, choose the weaker one.
Answer as JSON: {{"verdict": "supports|does_not_support|partial", "reason": "<one short sentence naming the check>"}}"""
PROMPT = PROMPT_V1  # kept so v1 results stay reproducible

SCHEMA = {"type": "OBJECT", "required": ["verdict", "reason"], "properties": {
    "verdict": {"type": "STRING", "enum": list(VERDICTS)}, "reason": {"type": "STRING"}}}


def parse_verdict(raw):
    """Strict parse of the model reply -> {'verdict', 'reason'}; raises ValueError if malformed."""
    try:
        d = json.loads(raw.strip().removeprefix("```json").removesuffix("```"))
        v = d["verdict"]
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"bad model output: {raw!r}") from e
    if v not in VERDICTS:
        raise ValueError(f"unknown verdict {v!r}")
    return {"verdict": v, "reason": str(d.get("reason", "")).strip()}


HEDGE = re.compile(r"\b(may|might|could|suggest\w*|potential\w*|whether|hypothes\w+|putative|likely|aim\w* to)\b", re.I)
NEGATE = re.compile(r"\b(not|no|neither|nor|failed|fail|without|unable|lack\w*)\b", re.I)
FUSION = re.compile(r"\bfusions?\b|\b[A-Z][A-Za-z0-9]+-[A-Z][A-Za-z0-9]+\b(?=\s+(rearrange|translocat))", re.I)
_alnum = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())


def cues(item):
    """Cheap rule pre-checks, passed to the model as hints (they are fallible, so not hard overrides)."""
    t, found = item["text"], []
    if HEDGE.search(t):
        found.append("hedging words: " + ", ".join(sorted({m.group(0).lower() for m in HEDGE.finditer(t)})))
    if NEGATE.search(t):
        found.append("negation words: " + ", ".join(sorted({m.group(0).lower() for m in NEGATE.finditer(t)})))
    if FUSION.search(t):
        found.append("mentions a fusion")
    missing = [a for a in item.get("agents", []) if _alnum(a) not in _alnum(t)]
    if missing:
        found.append("claimed entity not found literally (may be a synonym or a grounding error): " + ", ".join(missing))
    return "Automatic cues (may be wrong): " + "; ".join(found) + "\n" if found else ""


def majority(votes):
    """Majority verdict of the votes; a three-way split falls back to the weaker label 'partial'."""
    top = Counter(v["verdict"] for v in votes).most_common()
    return top[0][0] if len(top) == 1 or top[0][1] > top[1][1] else "partial"


def call_gemini(prompt, model=MODEL, retries=4, temperature=0, vote=0):
    """POST one prompt; disk-cached. Returns (parsed dict, usage dict). Never logs the key."""
    global _last_call
    key = hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()
    f = CACHE / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json",
                                 "responseSchema": SCHEMA}}
    err = None
    for attempt in range(retries):
        time.sleep(max(0, MIN_INTERVAL - (time.time() - _last_call)))
        _last_call = time.time()
        try:
            r = requests.post(URL.format(model), json=body, timeout=90,
                              headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            if r.status_code in (429, 500, 503):
                err = f"HTTP {r.status_code}"
                time.sleep(15 * (attempt + 1))
                continue
            if 400 <= r.status_code < 500:  # bad model/key/request: retrying will not help
                raise SystemExit(f"Gemini HTTP {r.status_code}: {r.text[:200]}")
            r.raise_for_status()
            j = r.json()
            out = parse_verdict(j["candidates"][0]["content"]["parts"][0]["text"])
            u = j.get("usageMetadata", {})
            res = [out, {"in": u.get("promptTokenCount", 0), "out": u.get("candidatesTokenCount", 0)}]
            CACHE.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(res), encoding="utf-8")
            return res
        except (ValueError, KeyError, IndexError, requests.RequestException) as e:
            err = type(e).__name__ + (f": {e}" if isinstance(e, ValueError) else "")
    if err == "HTTP 429":  # daily free-tier quota: stop instead of recording errors; a rerun resumes from the cache
        raise SystemExit("Gemini free-tier quota exhausted; rerun later, finished items are cached")
    raise RuntimeError(f"Gemini call failed after {retries} tries: {err}")


def verify(item, version="v1", votes=1):
    """item needs claim, pmid, text (v2 also agents). votes>1 samples at T=0.7 and takes the majority.
    Returns verdict dict plus token usage, or an 'error' entry."""
    try:
        text = item["text"].replace('"', "'")
        if version == "v1":
            prompt = PROMPT_V1.format(claim=item["claim"], pmid=item.get("pmid") or "n/a", text=text)
        else:
            prompt = PROMPT_V2.format(claim=item["claim"], pmid=item.get("pmid") or "n/a", text=text, cues=cues(item))
        runs = [call_gemini(prompt, temperature=0 if votes == 1 else 0.7, vote=i) for i in range(votes)]
        winner = majority([r[0] for r in runs])
        out = next((r[0] for r in runs if r[0]["verdict"] == winner), {"verdict": winner, "reason": "three-way split"})
        return {**out, "in": sum(r[1]["in"] for r in runs), "out": sum(r[1]["out"] for r in runs)}
    except RuntimeError as e:
        return {"verdict": "error", "reason": str(e), "in": 0, "out": 0}
