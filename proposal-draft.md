# Draft proposal: evidence-checked curation reports for disease maps (GSoC 2027, nrnb/GoogleSummerOfCode#262)
Contributor: Kushagra Pratap Singh. 175 hours, 12 weeks. Demo: https://github.com/kushagra0526/lung-map-evidence-assistant

## Problem
Disease map curators read papers and draw each reaction with PubMed IDs. Automated reports (Deep Research, GPT-Researcher) read well but are hard to trust: a curator cannot see which sentence supports which claim. The map itself stays manual; the tool should help a curator check and draft.

## What I found (SIRT1/PARP1; details, page numbers and counts in comparison.md)
Only this topic has both a human and an automated report linked in the issue, so this is a single-topic comparison: the Deep Research output against the human report by Luna, Aladjem and Kohn.
1. **Sources cannot be traced.** The automated report has 15 numbered references against 115 in the human one. Inline sources are domain labels, and three citation placeholders ([[A9]], [[A10]], [[A11]]) were left unresolved. Its reference 1 is the human report itself, so agreement with that report is not independent evidence.
2. **Depth on specific claims.** "AMPK activation inhibits SIRT1 (through mechanisms still being elucidated)" where the human report names the site (T344). DBC1 and E2F1 are absent (human body: 5 and 9 mentions); BMAL1 appears once against 8, and the CLOCK gene never.
3. **A strength of the automated report.** The PARP1-BRG1-SIRT1 axis (Chen et al., 2019, PMID 31291457) is absent from the 2013 review and is covered in 13 mentions. A plan should keep this recency advantage, not only add missing human content.
Limits: one topic pair; Deep Research counts are hand counts from page images; GPT-Researcher not run (one failed attempt); the lung cancer report has no linked automated counterpart.

## Focused plan
Fix difference 1 first, because it works for any report: split a draft report into claims, retrieve candidate evidence sentences (PubMed abstracts for PMIDs the map cites, EMMAA statements through a gpt-researcher CustomRetriever), and mark each claim supports / partial / does not support with the sentence and PMID shown. Then address difference 2 with a gap check against the map file: species and reactions in the NSCLC map (562 reactions, 396 species) that the report never mentions.

## Evidence that the checker is useful (PoC, held-out n = 180 EMMAA curations, results/table_test.md)
Balanced accuracy 0.694 for the v2 checklist prompt, against 0.593 (v1), 0.427 (keyword rule) and 0.333 (always "supports"). It recognises hedged claims (41 of 53) but flags only 31 of 60 wrong ones, so it is a triage aid, not a judge. It has not been run on Deep Research or GPT-Researcher text.

## Timeline (12 weeks)
- Weeks 1-2: run GPT-Researcher and Deep Research on two topics with human reports (SIRT1/PARP1, lung cancer map); build a labelled comparison set with the mentors; settle what counts as a gap.
- Weeks 3-4: claim splitter and evidence retrieval (PubMed, EMMAA CustomRetriever).
- Weeks 5-6: checker on report claims; measure against a hand-labelled sample of about 100 claims.
- Week 7: midterm: demo on SIRT1/PARP1 with a per-claim evidence table.
- Weeks 8-9: map-gap check against the NSCLC XML; CSV of candidate reactions with PMIDs for curator accept/reject.
- Weeks 10-11: integrate as a gpt-researcher option with docs and tests; compare cost and rate limits on the free tier.
- Week 12: final evaluation write-up, mentor-reviewed.

## AI-use disclosure
The PoC code and this draft were produced with AI assistance and checked by me; the evaluation numbers come from the committed results files.
