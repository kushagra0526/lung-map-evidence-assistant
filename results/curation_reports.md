# Example curation notes (NSCLC map x EMMAA luad)

### Reaction re476: PPAR-g activates EGFR

**Cited in the map:** [PMID 25168821](https://pubmed.ncbi.nlm.nih.gov/25168821/)

**Supporting evidence**
- none retrieved

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 32265701](https://pubmed.ncbi.nlm.nih.gov/32265701/) (Inhibition(EGFR, PPARG), belief 0.86): "The cellular experiments showed that HD-SB significantly induced cancer cell apoptosis, decreased p-EGFR, HSP90 and bcl-2 expressions, and increased PPARgamma, bax, cleaved caspase 3, cleaved PARP, p-AKT, and p-PI3K expressions compared with HD or SB treatment."  
  _Rule check: reversed direction (EMMAA has EGFR as the subject, the map has PPARG)_

**Suggested verdict:** Not supported by retrieved evidence. _Draft for curator review; a human decides._

### Reaction re119: EGFR activates Erlotinib

**Cited in the map:** [PMID 16361555](https://pubmed.ncbi.nlm.nih.gov/16361555/), [PMID 18696232](https://pubmed.ncbi.nlm.nih.gov/18696232/), [PMID 33777943](https://pubmed.ncbi.nlm.nih.gov/33777943/)

**Supporting evidence**
- none retrieved

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 27900074](https://pubmed.ncbi.nlm.nih.gov/27900074/) (Complex(erlotinib, EGFR), belief 1.00): "Erlotinib and gefitinib, 1st generation EGFR-TKIs, reversibly bind to EGFR, preventing its dimerization."  
  _Negation and polarity: the evidence states Erlotinib inhibits EGFR, whereas the claim states EGFR activates Erlotinib._
- [PMID 35729652](https://pubmed.ncbi.nlm.nih.gov/35729652/) (Inhibition(erlotinib, EGFR), belief 1.00): "With EGFR blocked by Erlotinib, EpiSCs showed reduced phosphorylation of Akt (30.4 ± 10.6%, P < 0.01) and mTOR (39.8 ± 12.8%, P < 0.01), impaired proliferation and migration after incubated for 24 h and 36 h (P < 0.05), and higher levels of apoptosis (11.9 ± 1.7%, P < 0.05), and rats showed slower wound healing from d7 to d14 after wounding (P < 0.01)."  
  _Rule check: reversed direction (EMMAA has ERLOTINIB as the subject, the map has EGFR)_
- [PMID 23671927](https://pubmed.ncbi.nlm.nih.gov/23671927/) (Activation(EGFR, erlotinib), belief 0.95): "Three EGFR targeting drugs, Cetuximab, Erlotinib and Tyrphostin AG1478 were used in combination with photodynamic therapy (PDT) in two EGFR positive cell lines, A-431 epidermoid skin carcinoma and WiDr colorectal adenocarcinoma cells."  
  _Co-mention: the evidence sentence merely lists EGFR and Erlotinib as targeting drugs without any stated interaction between them._
- [PMID 26515464](https://pubmed.ncbi.nlm.nih.gov/26515464/) (Phosphorylation(erlotinib, EGFR), belief 0.95): "Erlotinib and osimertinib similarly inhibited the phosphorylation of EGFR, AKT, and ERK."  
  _Rule check: reversed direction (EMMAA has ERLOTINIB as the subject, the map has EGFR)_
- [PMID 26325669](https://pubmed.ncbi.nlm.nih.gov/26325669/) (DecreaseAmount(erlotinib, EGFR), belief 0.95): "Erlotinib also reduced pEGFR Y845 levels, as previously demonstrated [XREF_BIBR, XREF_BIBR]."  
  _Rule check: reversed direction (EMMAA has ERLOTINIB as the subject, the map has EGFR)_
- [PMID 29568372](https://pubmed.ncbi.nlm.nih.gov/29568372/) (IncreaseAmount(erlotinib, EGFR), belief 0.95): "Differences in EGFR expression induced by Cetuximab and Erlotinib were evaluated by flow cytometry and western blotting."  
  _Rule check: reversed direction (EMMAA has ERLOTINIB as the subject, the map has EGFR)_
- [PMID 16361555](https://pubmed.ncbi.nlm.nih.gov/16361555/) (map-cited abstract): "Significant improvements in the outcome of non-small cell lung carcinoma (NSCLC) have been reported in patients treated with the epidermal growth factor receptor (EGFR) inhibitor, erlotinib."  
  _Negation and polarity check: the claim states EGFR activates erlotinib, but the evidence describes erlotinib as an EGFR inhibitor._
- [PMID 16361555](https://pubmed.ncbi.nlm.nih.gov/16361555/) (map-cited abstract): "Erlotinib sensitivity in a panel of 42 NSCLC cell lines was determined by EGFR-mediated proliferative potential, EGFR mutations, and/or EGFR gene amplification, thus supporting an underlying biological mechanism of receptor activation."  
  _1. Entities: Erlotinib does not activate EGFR, rather the sentence describes EGFR-mediated sensitivity to Erlotinib._

**Suggested verdict:** Not supported by retrieved evidence. _Draft for curator review; a human decides._

### Reaction re37: MIG-6 inhibits EGFR

**Cited in the map:** [PMID 24830724](https://pubmed.ncbi.nlm.nih.gov/24830724/)

**Supporting evidence**
- [PMID 33869036](https://pubmed.ncbi.nlm.nih.gov/33869036/) (Complex(ERRFI1, EGFR), belief 0.88): "ERRFI1 binds to EGFR family member proteins via its ErbB2-binding domain and inhibits the tyrosine kinase activity."  
  _Entities check: MIG-6 is a well-known synonym for ERRFI1 and EGFR family member proteins includes EGFR, and the sentence states it inhibits the tyrosine kinase activity, matching the claim._
- [PMID 24830724](https://pubmed.ncbi.nlm.nih.gov/24830724/) (map-cited abstract): "Here, we show that during transforming growth factor β (TGFβ)-mediated EMT, inhibition of the microRNAs 200 (miR200) family results in upregulated expression of the mitogen-inducible gene 6 (MIG6), a negative regulator of EGFR."  
  _Entity check and direct statement of the interaction._

**Partial / weaker evidence**
- [PMID 24830724](https://pubmed.ncbi.nlm.nih.gov/24830724/) (map-cited abstract): "The MIG6-mediated reduction of EGFR occurs concomitantly with a TGFβ-induced EMT-associated kinase switch of tumor cells to an AKT-activated EGFR-independent state."  
  _Activity vs amount check: the claim is inhibition of EGFR, but the sentence only describes the reduction of EGFR amount._

**Contradicting or non-supporting evidence**
- [PMID 32552717](https://pubmed.ncbi.nlm.nih.gov/32552717/) (Phosphorylation(EGFR, ERRFI1), belief 0.95): "More recent work showed that unlike wild type (WT) EGFR, mutant EGFR phosphorylates Mig-6 and phosphorylated Mig-6 negatively regulates the degradation of EGFR mutants in lung adenocarcinoma."  
  _Rule check: reversed direction (EMMAA has EGFR as the subject, the map has ERRFI1)_
- [PMID 35223886](https://pubmed.ncbi.nlm.nih.gov/35223886/) (Inhibition(ERRFI1, EGFR), belief 0.95): "Furthermore, we found that glucocorticoids can downregulate the expression of EGFR ligands, EGF and HB-EGF, while upregulate the expression of EGFR inhibitor, Gene 33, explaining how glucocorticoids suppress EGFR signaling."  
  _Entities: MIG-6 is not mentioned in the evidence sentence._
- [PMID 33853673](https://pubmed.ncbi.nlm.nih.gov/33853673/) (Activation(ERRFI1, EGFR), belief 0.94): "ERRFI1 expression was specifically and strongly (16-fold) upregulated in the LM S4 / F2T2 ^ tumor, explaining the downregulation of EGFR in this tumor in the absence of significantmRNA expression change."  
  _Rule check: opposite sign (Activation versus a map edge that inhibits)_

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._

### Reaction re52: MDM2 inhibits p53

**Cited in the map:** [PMID 19955655](https://pubmed.ncbi.nlm.nih.gov/19955655/), [PMID 22024162](https://pubmed.ncbi.nlm.nih.gov/22024162/), [PMID 22859294](https://pubmed.ncbi.nlm.nih.gov/22859294/), [PMID 30988629](https://pubmed.ncbi.nlm.nih.gov/30988629/)

**Supporting evidence**
- [PMID 33648535](https://pubmed.ncbi.nlm.nih.gov/33648535/) (Ubiquitination(MDM2, TP53), belief 1.00): "MDM2 ubiquitination of p53 facilitates its XPO1 mediated nuclear export, thus limiting p53 tumor suppressor functions."  
  _Check 9: The sentence directly states that MDM2 mediates ubiquitination of p53 to limit its functions, supporting the inhibition claim._

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 33144325](https://pubmed.ncbi.nlm.nih.gov/33144325/) (Complex(TP53, MDM2), belief 1.00): "We optimized DoMY-Seq by taking advantage of the well-described and high-affinity interaction between KRAS and CRAF, and we provide high resolution domain mapping on this and other protein interacting pairs, including CRAF-MEK1, RIT1-RGL3, and p53-MDM2."  
  _Co-mention: the entities are merely listed together as a protein interacting pair without a stated interaction type or direction._
- [PMID 33536467](https://pubmed.ncbi.nlm.nih.gov/33536467/) (DecreaseAmount(MDM2, TP53), belief 1.00): "All three inhibitors have been well characterized to upregulate transcription of p53 targets including Bax, Puma, CDKN1A, and MDM2 in TP53 wild-type cells XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR."  
  _Entities check: MDM2 is mentioned as a target of p53 transcription rather than inhibiting p53._
- [PMID 33150270](https://pubmed.ncbi.nlm.nih.gov/33150270/) (IncreaseAmount(TP53, MDM2), belief 0.92): "P53, in its turn, upregulated the expression of MDM2 via auto-regulatory loop."  
  _Rule check: reversed direction (EMMAA has TP53 as the subject, the map has MDM2)_
- [PMID 39164253](https://pubmed.ncbi.nlm.nih.gov/39164253/) (IncreaseAmount(MDM2, TP53), belief 0.88): "Here we show in cells lacking p53 expression that knockdown of Mdm2 or MdmX, as well as pharmacological inhibition of the Mdm2/MdmX complex, not only reduces cell migration and invasion, but also impairs cell spreading and focal adhesion formation."  
  _Rule check: opposite sign (IncreaseAmount versus a map edge that inhibits)_
- [PMID 32020437](https://pubmed.ncbi.nlm.nih.gov/32020437/) (Activation(TP53, MDM2), belief 0.86): "In acute myeloid leukemia (AML), TP53 mutations and dysregulation of wild-type p53 is common and supports an MDM2 antagonist as a therapy."  
  _Rule check: reversed direction (EMMAA has TP53 as the subject, the map has MDM2)_

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._

### Reaction re51: p53 activates MDM2

**Cited in the map:** [PMID 22024162](https://pubmed.ncbi.nlm.nih.gov/22024162/), [PMID 22859294](https://pubmed.ncbi.nlm.nih.gov/22859294/)

**Supporting evidence**
- [PMID 33150270](https://pubmed.ncbi.nlm.nih.gov/33150270/) (IncreaseAmount(TP53, MDM2), belief 0.92): "P53, in its turn, upregulated the expression of MDM2 via auto-regulatory loop."  
  _The sentence directly states that p53 upregulated the expression of MDM2, supporting the activation claim._

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 33144325](https://pubmed.ncbi.nlm.nih.gov/33144325/) (Complex(TP53, MDM2), belief 1.00): "We optimized DoMY-Seq by taking advantage of the well-described and high-affinity interaction between KRAS and CRAF, and we provide high resolution domain mapping on this and other protein interacting pairs, including CRAF-MEK1, RIT1-RGL3, and p53-MDM2."  
  _Co-mention: the entities are merely listed together as a protein interacting pair without stating that p53 activates MDM2._
- [PMID 33536467](https://pubmed.ncbi.nlm.nih.gov/33536467/) (DecreaseAmount(MDM2, TP53), belief 1.00): "All three inhibitors have been well characterized to upregulate transcription of p53 targets including Bax, Puma, CDKN1A, and MDM2 in TP53 wild-type cells XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR."  
  _Rule check: reversed direction (EMMAA has MDM2 as the subject, the map has TP53)_
- [PMID 33648535](https://pubmed.ncbi.nlm.nih.gov/33648535/) (Ubiquitination(MDM2, TP53), belief 1.00): "MDM2 ubiquitination of p53 facilitates its XPO1 mediated nuclear export, thus limiting p53 tumor suppressor functions."  
  _Rule check: reversed direction (EMMAA has MDM2 as the subject, the map has TP53)_
- [PMID 39164253](https://pubmed.ncbi.nlm.nih.gov/39164253/) (IncreaseAmount(MDM2, TP53), belief 0.88): "Here we show in cells lacking p53 expression that knockdown of Mdm2 or MdmX, as well as pharmacological inhibition of the Mdm2/MdmX complex, not only reduces cell migration and invasion, but also impairs cell spreading and focal adhesion formation."  
  _Rule check: reversed direction (EMMAA has MDM2 as the subject, the map has TP53)_
- [PMID 32020437](https://pubmed.ncbi.nlm.nih.gov/32020437/) (Activation(TP53, MDM2), belief 0.86): "In acute myeloid leukemia (AML), TP53 mutations and dysregulation of wild-type p53 is common and supports an MDM2 antagonist as a therapy."  
  _Co-mention: two entities merely listed together with no stated interaction between them_

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._
