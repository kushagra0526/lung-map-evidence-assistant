# Example curation notes (NSCLC map x EMMAA luad)

### Reaction re476: PPAR-g activates EGFR

**Cited in the map:** [PMID 25168821](https://pubmed.ncbi.nlm.nih.gov/25168821/)

**Supporting evidence (EMMAA luad)**
- none retrieved

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 32265701](https://pubmed.ncbi.nlm.nih.gov/32265701/) (Inhibition(EGFR, PPARG), belief 0.86): "The cellular experiments showed that HD-SB significantly induced cancer cell apoptosis, decreased p-EGFR, HSP90 and bcl-2 expressions, and increased PPARgamma, bax, cleaved caspase 3, cleaved PARP, p-AKT, and p-PI3K expressions compared with HD or SB treatment."  
  _Model: The evidence sentence states that treatment increased PPARgamma while decreasing p-EGFR, which contradicts the claim that PPAR-g activates EGFR._

**Suggested verdict:** Not supported by retrieved evidence. _Draft for curator review; a human decides._

### Reaction re119: EGFR activates Erlotinib

**Cited in the map:** [PMID 16361555](https://pubmed.ncbi.nlm.nih.gov/16361555/), [PMID 18696232](https://pubmed.ncbi.nlm.nih.gov/18696232/), [PMID 33777943](https://pubmed.ncbi.nlm.nih.gov/33777943/)

**Supporting evidence (EMMAA luad)**
- none retrieved

**Partial / weaker evidence**
- none retrieved

**Contradicting or non-supporting evidence**
- [PMID 27900074](https://pubmed.ncbi.nlm.nih.gov/27900074/) (Complex(erlotinib, EGFR), belief 1): "Erlotinib and gefitinib, 1st generation EGFR-TKIs, reversibly bind to EGFR, preventing its dimerization."  
  _Model: The evidence states that Erlotinib binds to EGFR and prevents its dimerization, rather than EGFR activating Erlotinib._
- [PMID 35729652](https://pubmed.ncbi.nlm.nih.gov/35729652/) (Inhibition(erlotinib, EGFR), belief 1): "With EGFR blocked by Erlotinib, EpiSCs showed reduced phosphorylation of Akt (30.4 ± 10.6%, P < 0.01) and mTOR (39.8 ± 12.8%, P < 0.01), impaired proliferation and migration after incubated for 24 h and 36 h (P < 0.05), and higher levels of apoptosis (11.9 ± 1.7%, P < 0.05), and rats showed slower wound healing from d7 to d14 after wounding (P < 0.01)."  
  _Model: The evidence sentence states that Erlotinib blocks EGFR rather than EGFR activating Erlotinib._
- [PMID 23671927](https://pubmed.ncbi.nlm.nih.gov/23671927/) (Activation(EGFR, erlotinib), belief 0.94999822853): "Three EGFR targeting drugs, Cetuximab, Erlotinib and Tyrphostin AG1478 were used in combination with photodynamic therapy (PDT) in two EGFR positive cell lines, A-431 epidermoid skin carcinoma and WiDr colorectal adenocarcinoma cells."  
  _Model: The evidence sentence only mentions that Erlotinib is an EGFR targeting drug used in combination therapies, but it does not state that EGFR activates Erlotinib._
- [PMID 26515464](https://pubmed.ncbi.nlm.nih.gov/26515464/) (Phosphorylation(erlotinib, EGFR), belief 0.9497812999999999): "Erlotinib and osimertinib similarly inhibited the phosphorylation of EGFR, AKT, and ERK."  
  _Model: The evidence sentence states that erlotinib inhibits the phosphorylation of EGFR, whereas the claim states that EGFR activates erlotinib._
- [PMID 26325669](https://pubmed.ncbi.nlm.nih.gov/26325669/) (DecreaseAmount(erlotinib, EGFR), belief 0.94757): "Erlotinib also reduced pEGFR Y845 levels, as previously demonstrated [XREF_BIBR, XREF_BIBR]."  
  _Model: The evidence sentence states that Erlotinib reduces pEGFR levels, which contradicts the claim that EGFR activates Erlotinib._
- [PMID 29568372](https://pubmed.ncbi.nlm.nih.gov/29568372/) (IncreaseAmount(erlotinib, EGFR), belief 0.94757): "Differences in EGFR expression induced by Cetuximab and Erlotinib were evaluated by flow cytometry and western blotting."  
  _Model: The evidence sentence merely discusses the evaluation of EGFR expression induced by drugs, not EGFR activating Erlotinib._

**Suggested verdict:** Not supported by retrieved evidence. _Draft for curator review; a human decides._

### Reaction re37: MIG-6 inhibits EGFR

**Cited in the map:** [PMID 24830724](https://pubmed.ncbi.nlm.nih.gov/24830724/)

**Supporting evidence (EMMAA luad)**
- [PMID 33869036](https://pubmed.ncbi.nlm.nih.gov/33869036/) (Complex(ERRFI1, EGFR), belief 0.8775000000000001): "ERRFI1 binds to EGFR family member proteins via its ErbB2-binding domain and inhibits the tyrosine kinase activity."  
  _Model: The evidence sentence states that ERRFI1 binds to EGFR family members and inhibits their tyrosine kinase activity, and MIG-6 is a well-known alias for ERRFI1._

**Partial / weaker evidence**
- [PMID 33853673](https://pubmed.ncbi.nlm.nih.gov/33853673/) (Activation(ERRFI1, EGFR), belief 0.9419): "ERRFI1 expression was specifically and strongly (16-fold) upregulated in the LM S4 / F2T2 ^ tumor, explaining the downregulation of EGFR in this tumor in the absence of significantmRNA expression change."  
  _Model: The sentence links ERRFI1 (which encodes MIG-6) upregulation to EGFR downregulation, but does not explicitly state a direct biochemical inhibition mechanism._

**Contradicting or non-supporting evidence**
- [PMID 32552717](https://pubmed.ncbi.nlm.nih.gov/32552717/) (Phosphorylation(EGFR, ERRFI1), belief 0.951): "More recent work showed that unlike wild type (WT) EGFR, mutant EGFR phosphorylates Mig-6 and phosphorylated Mig-6 negatively regulates the degradation of EGFR mutants in lung adenocarcinoma."  
  _Model: The evidence sentence states that mutant EGFR phosphorylates Mig-6 which negatively regulates the degradation of EGFR mutants, rather than Mig-6 inhibiting EGFR as claimed._
- [PMID 35223886](https://pubmed.ncbi.nlm.nih.gov/35223886/) (Inhibition(ERRFI1, EGFR), belief 0.9497812999999999): "Furthermore, we found that glucocorticoids can downregulate the expression of EGFR ligands, EGF and HB-EGF, while upregulate the expression of EGFR inhibitor, Gene 33, explaining how glucocorticoids suppress EGFR signaling."  
  _Model: The evidence sentence discusses Gene 33 as an EGFR inhibitor, but does not mention MIG-6 inhibiting EGFR._

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._

### Reaction re52: MDM2 inhibits p53

**Cited in the map:** [PMID 19955655](https://pubmed.ncbi.nlm.nih.gov/19955655/), [PMID 22024162](https://pubmed.ncbi.nlm.nih.gov/22024162/), [PMID 22859294](https://pubmed.ncbi.nlm.nih.gov/22859294/), [PMID 30988629](https://pubmed.ncbi.nlm.nih.gov/30988629/)

**Supporting evidence (EMMAA luad)**
- [PMID 33648535](https://pubmed.ncbi.nlm.nih.gov/33648535/) (Ubiquitination(MDM2, TP53), belief 1): "MDM2 ubiquitination of p53 facilitates its XPO1 mediated nuclear export, thus limiting p53 tumor suppressor functions."  
  _Model: The evidence sentence states that MDM2 ubiquitinates p53 to facilitate its export and limit its functions, which supports the claim that MDM2 inhibits p53._

**Partial / weaker evidence**
- [PMID 33144325](https://pubmed.ncbi.nlm.nih.gov/33144325/) (Complex(TP53, MDM2), belief 1): "We optimized DoMY-Seq by taking advantage of the well-described and high-affinity interaction between KRAS and CRAF, and we provide high resolution domain mapping on this and other protein interacting pairs, including CRAF-MEK1, RIT1-RGL3, and p53-MDM2."  
  _Model: The evidence sentence mentions the p53-MDM2 interacting pair and their high-affinity interaction, but it does not explicitly state the regulatory direction that MDM2 inhibits p53._

**Contradicting or non-supporting evidence**
- [PMID 33536467](https://pubmed.ncbi.nlm.nih.gov/33536467/) (DecreaseAmount(MDM2, TP53), belief 1): "All three inhibitors have been well characterized to upregulate transcription of p53 targets including Bax, Puma, CDKN1A, and MDM2 in TP53 wild-type cells XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR."  
  _Model: The evidence sentence discusses inhibitors upregulating transcription of p53 targets including MDM2, but does not state that MDM2 inhibits p53._
- [PMID 33150270](https://pubmed.ncbi.nlm.nih.gov/33150270/) (IncreaseAmount(TP53, MDM2), belief 0.923): "P53, in its turn, upregulated the expression of MDM2 via auto-regulatory loop."  
  _Model: The evidence sentence states that p53 upregulates MDM2, which is the reverse direction of the claimed MDM2 inhibits p53 relationship._
- [PMID 39164253](https://pubmed.ncbi.nlm.nih.gov/39164253/) (IncreaseAmount(MDM2, TP53), belief 0.8775000000000001): "Here we show in cells lacking p53 expression that knockdown of Mdm2 or MdmX, as well as pharmacological inhibition of the Mdm2/MdmX complex, not only reduces cell migration and invasion, but also impairs cell spreading and focal adhesion formation."  
  _Model: The evidence sentence discusses the effects of knocking down Mdm2 or MdmX in p53-null cells on cell migration, invasion, spreading, and focal adhesion, but it does not state that MDM2 inhibits p53._
- [PMID 32020437](https://pubmed.ncbi.nlm.nih.gov/32020437/) (Activation(TP53, MDM2), belief 0.86): "In acute myeloid leukemia (AML), TP53 mutations and dysregulation of wild-type p53 is common and supports an MDM2 antagonist as a therapy."  
  _Model: The evidence sentence mentions that p53 dysregulation supports an MDM2 antagonist therapy, but it does not state that MDM2 inhibits p53._

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._

### Reaction re51: p53 activates MDM2

**Cited in the map:** [PMID 22024162](https://pubmed.ncbi.nlm.nih.gov/22024162/), [PMID 22859294](https://pubmed.ncbi.nlm.nih.gov/22859294/)

**Supporting evidence (EMMAA luad)**
- [PMID 33536467](https://pubmed.ncbi.nlm.nih.gov/33536467/) (DecreaseAmount(MDM2, TP53), belief 1): "All three inhibitors have been well characterized to upregulate transcription of p53 targets including Bax, Puma, CDKN1A, and MDM2 in TP53 wild-type cells XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR, XREF_BIBR."  
  _Model: The evidence sentence states that inhibitors upregulate transcription of p53 targets including MDM2, confirming the activation relationship between p53 and MDM2._
- [PMID 33150270](https://pubmed.ncbi.nlm.nih.gov/33150270/) (IncreaseAmount(TP53, MDM2), belief 0.923): "P53, in its turn, upregulated the expression of MDM2 via auto-regulatory loop."  
  _Model: The evidence sentence explicitly states that P53 upregulated the expression of MDM2, which directly corresponds to the claim that p53 activates MDM2._

**Partial / weaker evidence**
- [PMID 33144325](https://pubmed.ncbi.nlm.nih.gov/33144325/) (Complex(TP53, MDM2), belief 1): "We optimized DoMY-Seq by taking advantage of the well-described and high-affinity interaction between KRAS and CRAF, and we provide high resolution domain mapping on this and other protein interacting pairs, including CRAF-MEK1, RIT1-RGL3, and p53-MDM2."  
  _Model: The sentence mentions the interaction between p53 and MDM2, but it describes a physical protein-protein interaction rather than the activation of MDM2 by p53._

**Contradicting or non-supporting evidence**
- [PMID 33648535](https://pubmed.ncbi.nlm.nih.gov/33648535/) (Ubiquitination(MDM2, TP53), belief 1): "MDM2 ubiquitination of p53 facilitates its XPO1 mediated nuclear export, thus limiting p53 tumor suppressor functions."  
  _Model: The evidence sentence discusses MDM2 ubiquitination of p53, which is the reverse of the claimed p53 activates MDM2 interaction._
- [PMID 39164253](https://pubmed.ncbi.nlm.nih.gov/39164253/) (IncreaseAmount(MDM2, TP53), belief 0.8775000000000001): "Here we show in cells lacking p53 expression that knockdown of Mdm2 or MdmX, as well as pharmacological inhibition of the Mdm2/MdmX complex, not only reduces cell migration and invasion, but also impairs cell spreading and focal adhesion formation."  
  _Model: The evidence sentence investigates the effects of Mdm2 knockdown in cells lacking p53, rather than stating that p53 activates MDM2._
- [PMID 32020437](https://pubmed.ncbi.nlm.nih.gov/32020437/) (Activation(TP53, MDM2), belief 0.86): "In acute myeloid leukemia (AML), TP53 mutations and dysregulation of wild-type p53 is common and supports an MDM2 antagonist as a therapy."  
  _Model: The evidence sentence mentions TP53 mutations and an MDM2 antagonist as therapy in AML, but does not state that p53 activates MDM2._

**Suggested verdict:** Mixed: supporting and contradicting evidence. _Draft for curator review; a human decides._
