# lung-map-evidence-assistant

Proof of concept for [nrnb/GoogleSummerOfCode#262](https://github.com/nrnb/GoogleSummerOfCode/issues/262) (curating the lung cancer / NSCLC disease map).

The map stays manual. This tool only helps a human curator check a reaction against the literature and writes a draft curation note with PubMed links. Every verdict is a suggestion for the curator to confirm or overturn.

## Problem

Curators read papers and draw reactions in CellDesigner with PMIDs. EMMAA already holds machine-extracted statements with evidence sentences, but extraction errors are common, so raw statements cannot be trusted. Question: can an LLM check "does this sentence support this claim?" well enough to help a curator?

## Approach

1. **Gold set** (`emmaa.py`): human curations from the EMMAA REST API across all 17 EMMAA models. Curations are per (statement, evidence sentence), and that is the unit evaluated. Labels follow EMMAA's own rule: any `correct` tag means correct; only `act_vs_amt` or `hypothesis` means partial; any other tag (`no_relation`, `wrong_relation`, `grounding`, `polarity`, ...) means incorrect.
2. **Verifier** (`verifier.py`): Gemini (`gemini-3.5-flash-lite`, free tier, temperature 0) returns strict JSON `{verdict: supports | partial | does_not_support, reason}`, with schema-constrained output, strict parsing, retries, call spacing and a disk cache.
   - **v1:** a short prompt.
   - **v2:** a checklist prompt (entities, co-mention without interaction, fusion gene vs complex, reversed direction, negation and polarity, activity vs amount, hedging, non-human or unrelated context). Cheap regex pre-checks for hedging, negation, fusions and missing entity names are passed to the model as hints, not as overrides. A 3-vote majority option exists but was not evaluated (see future work).
3. **Evaluation** (`scoring.py`): two baselines, "always supports" and a keyword rule (both entities plus a relation word means supports, hedging words mean partial, otherwise does not support).
4. **Curation notes** (`report.py`, `pubmed.py`, `nsclc.py`): the [NSCLC map](https://github.com/gsb-sai/NSCLC) is parsed into 562 reactions. Species names are mapped to HGNC symbols (149 of 359 map uniquely). For 5 simple signed map edges, evidence comes from two places:
   - EMMAA `luad` statements for the same gene pair, after a rule check that drops statements with reversed direction or opposite sign.
   - Sentences that name both entities, taken from the abstracts (PubMed E-utilities) of the PMIDs the map itself cites.

   Each piece of evidence is verified with v2 and written up as a curator's note.

## Data and split

- 323 curated evidence items were collected; 308 with sentence text are used.
- The collection took every incorrect and partial curated statement, plus up to 25 correct statements per model (a deterministic sample). Pulling every correct curation was too slow for this PoC.
- Split by statement hash, so one statement never sits in both sets:
  - **Dev** (used for prompt work): 128 items, 43 correct, 36 partial, 49 incorrect.
  - **Test** (held out, run once per configuration after the v2 prompt was frozen): 180 items, 67 correct, 53 partial, 60 incorrect.

**Class mix caveat:** correct items are undersampled. Real EMMAA curations are about 85% correct, while this test set is 37%. Plain accuracy and the incorrect-class precision depend on that mix, so **balanced accuracy (mean recall over the three classes) is the main metric**. Incorrect-class precision would be lower at the natural mix.

## Results on the held-out test set (n = 180)

The v2 prompt was tuned on dev in two rounds: the checklist, then an activity-vs-amount rule added after most dev "partial" items were misread as support. The test set was not looked at before these runs.

| run | balanced acc | accuracy | incorrect P | incorrect R | incorrect F1 | tokens/item |
|---|---|---|---|---|---|---|
| always supports | 0.333 | 0.372 | 0.000 | 0.000 | 0.000 | 0 |
| keyword baseline | 0.427 | 0.439 | 0.423 | 0.683 | 0.522 | 0 |
| v1 | 0.593 | 0.617 | 0.857 | 0.500 | 0.632 | 268 |
| v2 | **0.694** | 0.694 | 0.795 | 0.517 | 0.626 | 585 |

Confusion matrices (rows gold, columns predicted):

| v1 | supports | partial | does_not_support |
|---|---|---|---|
| correct (67) | 63 | 3 | 1 |
| partial (53) | 31 | 18 | 4 |
| incorrect (60) | 20 | 10 | 30 |

| v2 | supports | partial | does_not_support |
|---|---|---|---|
| correct (67) | 53 | 9 | 5 |
| partial (53) | 9 | 41 | 3 |
| incorrect (60) | 15 | 14 | 31 |

What this says, without spin:
- **Partial items drive the gain.** Balanced accuracy goes from 0.59 to 0.69, almost entirely because v2 recognises partial (hypothesis or activity vs amount) items: 41 of 53, against 18 of 53 for v1.
- **Not better at catching wrong statements.** Incorrect-class F1 is the same (0.63 vs 0.63). Recall rises slightly (30 to 31 of 60), precision drops (0.86 to 0.80), and the 14 incorrect items v2 calls "partial" count as misses here.
- **More false alarms on correct items.** v2 confirms 53 of 67 correct items against 63 of 67 for v1. A curator would see more good evidence flagged for a second look.
- **The keyword baseline is weak.** It catches more incorrect items (0.68 recall) only by flagging half of everything.
- Dev results were higher (v2 balanced accuracy 0.70, incorrect F1 0.74) because the prompt was tuned there. The test numbers are the ones to quote.
- Cost is about 590 tokens per item for v2 against 270 for v1, $0 on the free tier.

Run outputs: `results/test_v1_1vote.json`, `results/test_v2_1vote.json`, `results/table_test.md`, and the dev equivalents (`dev_v2a` is the first v2 draft).

## Curation notes (`results/curation_reports.md`)

Five map edges: PPAR-g activates EGFR, EGFR activates Erlotinib, MIG-6 inhibits EGFR, MDM2 inhibits p53, p53 activates MDM2.

- **Direction fix.** In v1, a `DecreaseAmount(MDM2, TP53)` sentence was counted as support for "p53 activates MDM2". The rule check now drops EMMAA statements whose subject is the map's target, or whose sign is opposite, before any LLM call. In the regenerated note, that statement and `Ubiquitination(MDM2, TP53)` are listed as non-supporting (reversed direction). The only support left is "P53 ... upregulated the expression of MDM2" (`IncreaseAmount(TP53, MDM2)`).
- **The check works on direction only.** The model still marked that IncreaseAmount sentence "supports" for an activation edge, although check 6 asks for "partial" on activity vs amount. The prompt does not apply the check consistently.
- **The map's own citations rarely state the edge in one sentence.** For MDM2/p53, none of the 4 cited abstracts has a sentence naming both entities, because they are about TGF-beta and EMT. The abstract step only helped for MIG-6/EGFR and Erlotinib.
- **"Mixed" is a crude summary.** Retrieval is a gene-pair match, so many EMMAA sentences are off-topic and correctly marked non-supporting. "EGFR activates Erlotinib" is how the map draws a drug edge, not a biological claim.

## Limits

- The test set is small (180 items, 60 incorrect) and drawn from many EMMAA models (36% covid19, 11% luad), not lung cancer alone. Results may differ on luad-only data.
- Class mix is artificial (see above). Only one model and one prompt per version were tested, with no repeat runs and temperature 0.
- The verifier sees one sentence with no surrounding context.
- The v2 prompt was written after reading v1's errors on the first luad-only gold set (96 items), some of which may share statements with the test split. The two dev-tuning rounds used dev only.
- HGNC mapping covers a minority of map species (unique matches only), so few map edges can be checked.
- The EMMAA `luad` snapshot is from 2024-08-01.

## Future work

- Evaluate the 3-vote self-consistency option (implemented, `votes=3`), which needs about 3x the free-tier quota.
- Compare other models (a larger Gemini, an open model) on the same frozen test split.
- More curator labels, especially for lung cancer statements and for "incorrect" cases, plus a test set at the natural class mix.
- Map more species names (complexes, families, drugs) to identifiers so more map edges can be checked.
- Read full text or the abstract around each cited sentence, not just one sentence.

## Run

```
pip install -r requirements.txt
export GEMINI_API_KEY=...                      # never committed or printed
python -m lung_map_assistant fetch             # NSCLC map + 50 MB luad statements (for the notes)
python -m lung_map_assistant.emmaa --all       # rebuild data/gold_all.json (slow; the file is committed)
python -m lung_map_assistant split             # data/dev.json, data/test.json
python -m lung_map_assistant run dev v2 1      # results/dev_v2_1vote.json
python -m lung_map_assistant eval dev results/dev_v1_1vote.json results/dev_v2_1vote.json
python -m lung_map_assistant report            # curation notes
python -m pytest
```

`GEMINI_MODEL` and `GEMINI_MIN_INTERVAL` override the model and call spacing. Runs resume from `cache/`. When the free-tier daily quota runs out, a run stops cleanly and can be rerun later.

## Fit with gpt-researcher

gpt-researcher plans sub-queries, retrieves sources and writes a cited report. Two steps map directly:
- **Retriever:** given a map reaction, return EMMAA statements and evidence sentences with PMIDs for that gene pair (`report.index_by_pair`, `pick_evidence`), plus sentences from the abstracts the map cites (`pubmed.relevant_sentences`).
- **Verifier:** between retrieval and writing, run the direction/sign rule check and `verifier.verify` on each (reaction, sentence) pair, so the report's supporting and contradicting sections come from checked evidence.

  With incorrect-class recall around 0.5, the verifier is a ranking aid for the curator, not a filter to trust on its own.

## SIRT1/PARP1 comparison and GSoC plan (nrnb/GoogleSummerOfCode#262)

[comparison.md](comparison.md) compares the Deep Research report linked in the issue with the human SIRT1/PARP1 review (Luna, Aladjem, Kohn 2013): sources, quotes with pages, counts and what the checker above would address. [proposal-draft.md](proposal-draft.md) is the draft plan; [job2-changes.md](job2-changes.md) lists the corrections made to the first version. Only this one topic had both reports linked in the issue.

## AI-use disclosure

This repository was built with Claude Code (Anthropic); the verifier calls Gemini. Code, results and text were produced with AI assistance and reviewed by the repository owner.
