"""Ask Gemini whether an evidence sentence supports a claimed interaction."""
import hashlib
import json
import os
import time
from pathlib import Path

import requests

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
CACHE = Path("cache/llm")
MIN_INTERVAL = float(os.environ.get("GEMINI_MIN_INTERVAL", "5"))  # s between calls; free tier is ~15 req/min
VERDICTS = ("supports", "does_not_support", "partial")
_last_call = 0.0

PROMPT = """You are helping a biocurator check a machine-extracted statement against its evidence sentence.

Claim (INDRA-style, subject first): {claim}
Evidence sentence (from PubMed {pmid}): "{text}"

Decide using ONLY the sentence:
- supports: the sentence directly states the claimed interaction between exactly these entities, with the claimed type and direction.
- partial: the sentence supports a related but weaker or different claim (e.g. only a hypothesis, activity vs. amount, wrong residue, association instead of regulation).
- does_not_support: the entities are mis-identified, the relation is absent, reversed or negated, or the sentence is only background.
Answer as JSON: {{"verdict": "supports|does_not_support|partial", "reason": "<one short sentence>"}}"""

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


def call_gemini(prompt, model=MODEL, retries=4):
    """POST one prompt; disk-cached. Returns (parsed dict, usage dict). Never logs the key."""
    global _last_call
    key = hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()
    f = CACHE / f"{key}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json",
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
    raise RuntimeError(f"Gemini call failed after {retries} tries: {err}")


def verify(item):
    """item needs claim, pmid, text. Returns verdict dict plus token usage, or an 'error' entry."""
    try:
        out, usage = call_gemini(PROMPT.format(claim=item["claim"], pmid=item.get("pmid") or "n/a",
                                               text=item["text"].replace('"', "'")))
        return {**out, **usage}
    except RuntimeError as e:
        return {"verdict": "error", "reason": str(e), "in": 0, "out": 0}
