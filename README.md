# lung-map-evidence-assistant

Proof of concept 1 for [nrnb/GoogleSummerOfCode#262](https://github.com/nrnb/GoogleSummerOfCode/issues/262) (curating the lung cancer / NSCLC disease map).

The map stays manual. This tool only helps a human curator check a reaction against the literature and writes a draft curation note with PubMed links. Every verdict is a suggestion for the curator to confirm or overturn.

## Problem

Curators read papers and draw reactions in CellDesigner with PMIDs. EMMAA's `luad` model already holds machine-extracted statements with evidence sentences, but extraction errors are common, so raw statements cannot be trusted. Question: can an LLM filter those evidence sentences well enough to be useful for a curator?

## Approach

1. **Data** (`emmaa.py`, `nsclc.py`): statements, evidence sentences and human curations from the EMMAA REST API (model `luad`, snapshot 2024-08-01). The [NSCLC map](https://github.com/gsb-sai/NSCLC) is parsed into 562 reactions with species names and PMIDs; names are mapped to HGNC symbols through the HGNC REST API (149 of 359 species names map uniquely, the rest are drug names, complexes, families and processes).
2. **Verifier** (`verifier.py`): for one (claim, evidence sentence) pair, Gemini (`gemini-3.5-flash-lite`, free tier, temperature 0) returns strict JSON `{verdict: supports | partial | does_not_support, reason}`. Schema-constrained output, strict parsing, retries on 429/5xx or malformed output, 5 s spacing between calls, every response cached on disk.
3. **Evaluation** (`scoring.py`): against the human curations.
4. **Reports** (`report.py`): for 5 simple map edges whose gene pair appears in EMMAA statements, collect up to 6 evidence sentences, verify each against the map's claim, and write a curator-style note.

## Gold set (smaller than advertised)

EMMAA curations are stored per (statement, evidence sentence). The API lists 130 curated statements (117 correct, 9 incorrect, 4 partial), but only **43 of them still have a curated evidence sentence in the current model**. That gives **96 curated evidence items: 85 correct, 4 partial, 7 incorrect** (tags: 3 `no_relation`, 2 `wrong_relation`, 1 `grounding`, 1 `entity_boundaries`). Labels follow EMMAA's own rule: any `correct` tag means correct; only `act_vs_amt`/`hypothesis` means partial; anything else is incorrect. With 7 incorrect examples, every number about the incorrect class is very noisy.

## Results (`results/metrics.json`)

Accuracy over three classes: **87.5%** (84/96), but 85 of 96 items are "correct", so always answering "supports" would score 88.5%. Accuracy alone is not informative here.

| Gold \ Predicted | supports | partial | does_not_support |
|---|---|---|---|
| correct (85) | 82 | 2 | 1 |
| partial (4) | 3 | 1 | 0 |
| incorrect (7) | 3 | 3 | 1 |

"Incorrect" class (the one a curator wants to catch): precision 0.50 (1 of 2 flagged), **recall 0.14 (1 of 7)**, F1 0.22.

Recall by curator error tag: `entity_boundaries` 1/1, `wrong_relation` 0/2, `no_relation` 0/3, `grounding` 0/1.

Cost: about 218 input and 38 output tokens per statement, $0 on the free tier. No call failed after retries.

## What went wrong

The model is too lenient. It accepted a "KIAA1549-BRAF fusion" and an "EGFR-RAD51 fusion" as a protein complex, and rated sentences that merely name two genes together ("KRAS co-mutation with LKB1 or TP53") as partial support for a complex. These are the typical failure of machine reading, and the verifier shares it. I did not tune the prompt on these 7 items, which would overfit; a stricter prompt (a fusion is not a complex, co-mention is not interaction) is the obvious next experiment, ideally with more incorrect examples than EMMAA currently has.

## Curation notes (`results/curation_reports.md`)

Five notes: PPAR-g→EGFR, EGFR→Erlotinib, MIG-6→EGFR, MDM2→p53, p53→MDM2. Caveats seen in them:
- Retrieval is only a name match on the gene pair, so many retrieved sentences are off-topic and the model correctly says "does not support". The note lumps these with real contradictions; the heading "Contradicting or non-supporting" is accurate, the suggested verdict ("Mixed") is crude.
- In the p53→MDM2 note the model marked a `DecreaseAmount(MDM2, TP53)` sentence as supporting. The reason it gives is plausible on the sentence alone but the statement is about the opposite direction, so a curator must read the evidence, not the verdict.
- Only 5 pairs were found where both names map to HGNC and EMMAA has a statement; map PMIDs are listed but their abstracts are not read.
- "EGFR activates Erlotinib" is how the map draws a drug edge, not a claim about biology.

## Limits

- 96 gold items, 7 incorrect: no statistical conclusion about error detection is possible.
- The verifier sees one sentence, no context, so hypotheses and negations beyond the sentence are invisible.
- One model, one prompt, temperature 0, no repeat runs.
- EMMAA `luad` snapshot is from 2024-08-01.
- HGNC mapping covers a minority of species names (unique matches only).

## Run

```
pip install -r requirements.txt
export GEMINI_API_KEY=...        # never committed or printed
python -m lung_map_assistant fetch    # NSCLC map, EMMAA gold set, 50 MB statements file
python -m lung_map_assistant verify   # ~8 min on the free tier, resumable via cache/
python -m lung_map_assistant eval
python -m lung_map_assistant report
python -m pytest
```
`GEMINI_MODEL` and `GEMINI_MIN_INTERVAL` override the model and call spacing.

## Fit with gpt-researcher

gpt-researcher plans sub-queries, retrieves sources and writes a cited report. Two steps map directly:
- **Retriever:** a retriever that, given a map reaction, returns EMMAA statements and evidence sentences with PMIDs for that gene pair (`report.index_by_pair`, `pick_evidence`), alongside web/PubMed results.
- **Verifier:** a step between retrieval and report writing that runs `verifier.verify` on each (reaction, sentence) pair and drops or flags does-not-support evidence, so the report's "supporting" and "contradicting" sections come from checked evidence. Given the 1/7 recall above, the verifier would currently be a ranking aid and not a gate.

## AI-use disclosure

This repository was built with Claude Code (Anthropic); the verifier calls Gemini. Code, results and text were produced with AI assistance and reviewed by the repository owner.
