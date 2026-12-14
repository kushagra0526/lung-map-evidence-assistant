# Automated vs human report: what the issue links to (nrnb/GoogleSummerOfCode#262)

## 1. What the issue links (read 2026-12-14; nothing assumed beyond these)
| item | link | used here |
|---|---|---|
| GPT-Researcher repo | https://github.com/assafelovic/gpt-researcher | not run (see section 2) |
| EMMAA | https://emmaa.indra.bio/ | PoC data source, not a report |
| Deep Research output (SIRT1/PARP1) | https://drive.google.com/file/d/19z-PIz3JQLlOlv1wj-tFTgtK0px2-rqg/view (title "sirt1_parp1_chatgpt_deep_research.pdf", 22 MB) | read in full from the 12 page images (the PDF is a screenshot with no text layer) |
| Human report (SIRT1/PARP1), Luna, Aladjem, Kohn | https://pmc.ncbi.nlm.nih.gov/articles/PMC3898398/ | read in full (HTML) |
| Human lung cancer report | https://link.springer.com/article/10.1007/s00335-025-10110-6 | not compared: the issue links no automated version of it |
| DiseaseMaps projects | https://disease-maps.io/projects/ | not a report |
| PD map text and PD map | https://pmc.ncbi.nlm.nih.gov/articles/PMC4153395/ , https://pdmap.uni.lu | not compared: no automated version linked |

Only one topic has both a human report and a linked automated report: **SIRT1/PARP1**. The issue links no GPT-Researcher output at all. So this comparison covers one topic, not two (second topic: see section 2).

## 2. Topic 2 and GPT-Researcher
Not done. `pip install gpt-researcher` worked (a fresh virtualenv, Python 3.14). One run on the lung cancer topic with Gemini (gemini-3.5-flash-lite, free tier, DuckDuckGo retriever) failed before any report was written: `TypeError: expected string or bytes-like object, got 'list'` (the model reply arrives as a list of parts that gpt-researcher's json_repair step cannot parse). No rate limit was hit. Not retried; likely needs a gpt-researcher or langchain-google-genai version fix, or a different model setting. So there is no GPT-Researcher output here.

## 3. Differences, SIRT1/PARP1 (Deep Research PDF vs human report PMC3898398)
**Only one topic had both reports linked in the issue** (SIRT1/PARP1). This table covers that topic only. The human lung cancer report has no linked automated counterpart, and no GPT-Researcher output exists (section 2).

How it was checked (2026-12-14): the Deep Research PDF (12 pages, a screenshot of a ChatGPT page, no text layer) was rendered to images and every quote below was read on the page named. The human report is the PMC HTML page (no page numbers; section names given; it is Genome Integrity 2013, 4:6, one article number). Counts are case-insensitive whole words. Deep Research counts are hand counts from the page images (pages 2-11), so treat them as exact to within a miss or two; Google Drive's OCR of the same PDF gave BRG1 = 12 where I count 13. Human counts are exact.

| # | type | difference | automated quote (page) | human quote (section) |
|---|---|---|---|---|
| 1 | circular source | Reference 1 of the automated report is the human report itself (Luna, Aladjem, Kohn 2013). I did not check how much of the text came from it, but agreement with it is not independent evidence. Several mechanisms are shared: K734 sumoylation by SUMO1, NMNAT1 phosphorylation at S136 by PKC. | "SIRT1/PARP1 crosstalk: connecting DNA damage and metabolism" (p. 11, ref 1) | same title (page title) |
| 2 | missing citations | The automated report has 15 numbered references against 115 in the human report. Inline sources are domain labels, not numbered references, and three citation placeholders were left unresolved. The PDF has no link data, so I could not check where the labels point. | "preventing it from triggering apoptosis in response to DNA damage[[A9]]" (p. 5; also [[A10]] p. 7, [[A11]] p. 8); label "PMC.NCBI.NLM.NIH.GOV" (p. 2) | numbered refs [1]-[115] (References) |
| 3 | missing claims | DBC1 and E2F1 are absent from the automated report. Human: DBC1 5 times in the body (9 with references), E2F1 9 (10). | none (0 and 0 in pp. 2-11) | "help sequester DBC1, an inhibitor of SIRT1" (Co-regulation of SIRT1 and PARP1) |
| 4 | depth | Circadian regulation is one paragraph in the automated report and its own section in the human one. BMAL1: 1 vs 8 (9 with references). CLOCK: the automated text has only the lowercase word "clock" (4 times, as a general term, never the gene); the human body has CLOCK 10 times (7 in capitals). | "deacetylating BMAL1 and PER2" (p. 6) | "transactivating CLOCK/BMAL1 heterodimer" (Circadian rhythms) |
| 5 | vague mechanism | The human report names the AMPK site on SIRT1; the automated report does not. | "through mechanisms still being elucidated" (p. 3) | "AMPK phosphorylates human SIRT1 at T344" (Post-transcriptional regulation) |
| 6 | newer finding absent from the 2013 review (a strength of the automated report) | The PARP1-BRG1-SIRT1 axis is from 2019 (Chen et al., Nucleic Acids Res 2019;47(16):8563-8580, PMID 31291457, PMC7145522), six years after the human review. BRG1: 13 times in the automated report, 0 in the human one. Small flaw: the reference list names "Zhang, H." as first author, PubMed lists Chen Y first; the text says "Chen et al.". | "A PARP1-BRG1-SIRT1 axis promotes HR repair by reducing nucleosome density at DNA damage sites" (p. 11, ref 7) | none (the term is absent) |

Dropped from the earlier draft: the "possible wrong name (PARC vs PARG)" row. The page image (p. 5) reads "PARP1 degrading PAR chains via PARG", so PARC was an error in Google Drive's OCR text, not in the report.

## 4. The most important difference types
1. **Citations that cannot be checked** (rows 1, 2): a claim such as "AMPK activation inhibits SIRT1" has no per-claim numbered source, and agreement with its own reference 1 is not independent.
2. **Depth on specific claims** (rows 3-5): the human report carries residue-level and gene-level facts (T344, DBC1, CLOCK/BMAL1) the automated report skips or hedges. Against that, the automated report adds a 2019 finding (row 6) the 2013 review cannot have, so it is stronger on recency.

## 5. How the PoC evidence checker addresses difference type 1
The checker (`lung_map_assistant/verifier.py`, v2) takes one claim plus one evidence sentence and returns supports / partial / does_not_support. A claim-by-claim pass over a report would give each sentence an evidence sentence to be checked against. Held-out test, n = 180 EMMAA curations (results/table_test.md):

| run | balanced accuracy | incorrect P | incorrect R | partial recall |
|---|---|---|---|---|
| always "supports" | 0.333 | 0.000 | 0.000 | 0/53 |
| keyword baseline | 0.427 | 0.423 | 0.683 | 8/53 |
| v1 (short prompt) | 0.593 | 0.857 | 0.500 | 18/53 |
| v2 (checklist) | **0.694** | 0.795 | 0.517 | **41/53** |

Reading: v2 recognises hedged or activity-vs-amount claims (41 of 53) that a reader would otherwise accept, but it still misses about half of the wrong ones (31 of 60 flagged). It was evaluated on EMMAA statements, **not** on Deep Research or GPT-Researcher sentences. Applying it to rows like #3 above is the proposed work, not a result.
