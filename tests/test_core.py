from pathlib import Path

import pytest

from lung_map_assistant import emmaa, nsclc, scoring, verifier


def test_parse_verdict_ok_and_fenced():
    assert verifier.parse_verdict('{"verdict": "supports", "reason": " ok "}') == {"verdict": "supports", "reason": "ok"}
    assert verifier.parse_verdict('```json\n{"verdict": "partial", "reason": "x"}\n```')["verdict"] == "partial"


@pytest.mark.parametrize("raw", ["not json", '{"reason": "x"}', '{"verdict": "maybe", "reason": "x"}', "null"])
def test_parse_verdict_rejects_bad(raw):
    with pytest.raises(ValueError):
        verifier.parse_verdict(raw)


def test_label_from_tags():
    assert emmaa.label_from_tags(["correct", "grounding"]) == "correct"
    assert emmaa.label_from_tags(["hypothesis", "act_vs_amt"]) == "partial"
    assert emmaa.label_from_tags(["hypothesis", "grounding"]) == "incorrect"
    assert emmaa.label_from_tags(["no_relation"]) == "incorrect"


def test_claim_text_directed_and_complex():
    st = {"type": "Phosphorylation", "enz": {"name": "MAPK1"}, "sub": {"name": "SMAD3"}, "residue": "S"}
    assert emmaa.claim_text(st) == "Phosphorylation(MAPK1, SMAD3) residue=S"
    assert emmaa.claim_text({"type": "Complex", "members": [{"name": "A"}, {"name": "B"}]}) == "Complex(A, B)"


def rows():
    mk = lambda label, verdict, tags=(): {"label": label, "verdict": verdict, "tags": list(tags)}
    return [mk("correct", "supports"), mk("correct", "supports"), mk("correct", "does_not_support"),
            mk("incorrect", "does_not_support", ["grounding"]), mk("incorrect", "supports", ["no_relation"]),
            mk("partial", "partial")]


def test_scoring():
    r = rows()
    assert scoring.accuracy(r) == pytest.approx(4 / 6)
    s = scoring.prf(r)
    assert (s["tp"], s["predicted"], s["gold"]) == (1, 2, 2)
    assert s["precision"] == s["recall"] == 0.5
    assert scoring.by_error_tag(r) == {"grounding": (1, 1), "no_relation": (0, 1)}
    assert scoring.prf([]) ["f1"] == 0.0


def test_nsclc_describe():
    r = {"type": "NEGATIVE_INFLUENCE", "reactants": ["A"], "products": ["B"], "modifiers": []}
    assert nsclc.describe(r) == "A inhibits B"
    r = {"type": "STATE_TRANSITION", "reactants": ["A"], "products": ["A_P"], "modifiers": [("PHYSICAL_STIMULATION", "TGFB")]}
    assert "physical stimulation by TGFB" in nsclc.describe(r)


@pytest.mark.skipif(not Path("data/NSCLC.xml").exists(), reason="run fetch first")
def test_nsclc_load_real_map():
    rs = nsclc.load("data/NSCLC.xml")
    assert len(rs) == 562 and sum(1 for x in rs if x["pmids"]) > 500


PM_XML = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article>
<ArticleTitle>A <i>title</i></ArticleTitle><Abstract><AbstractText Label="A">First part.</AbstractText>
<AbstractText>Second <b>part</b>.</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID>2</PMID><Article><ArticleTitle>No abstract</ArticleTitle></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""


def test_parse_abstracts():
    from lung_map_assistant import pubmed
    r = pubmed.parse_abstracts(PM_XML)
    assert r["1"] == {"title": "A title", "abstract": "First part. Second part."}
    assert r["2"]["abstract"] == ""


def test_relevant_sentences():
    from lung_map_assistant import pubmed
    t = "MDM2 binds p53. We studied lung cells. Mdm2 ubiquitinates TP53 and limits it."
    assert pubmed.relevant_sentences(t, ["MDM2"], ["p53", "TP53"]) == ["MDM2 binds p53.", "Mdm2 ubiquitinates TP53 and limits it."]
    assert pubmed.relevant_sentences(t, ["MDM2"], ["EGFR"]) == []


def test_balanced_accuracy_and_baselines():
    r = [{"label": "correct", "verdict": "supports"}, {"label": "correct", "verdict": "supports"},
         {"label": "incorrect", "verdict": "supports"}]
    assert scoring.balanced_accuracy(r) == pytest.approx(0.5)
    it = {"agents": ["MDM2", "TP53"], "text": "MDM2 inhibits TP53."}
    assert scoring.keyword_baseline(it) == "supports"
    assert scoring.keyword_baseline({**it, "text": "MDM2 may inhibit TP53."}) == "partial"
    assert scoring.keyword_baseline({**it, "text": "MDM2 was studied."}) == "does_not_support"


def test_split_is_deterministic_and_balanced():
    assert scoring.split_of("123") == scoring.split_of("123")
    assert 350 < sum(scoring.split_of(i) == "test" for i in range(1000)) < 650


def test_direction_check():
    from lung_map_assistant import report
    r = {"type": "POSITIVE_INFLUENCE", "reactants": ["TP53"], "products": ["MDM2"]}
    st = lambda t, a, b: {"type": t, "subj": {"name": a}, "obj": {"name": b}}
    assert report.direction_check(r, st("IncreaseAmount", "TP53", "MDM2")) is None
    assert "reversed" in report.direction_check(r, st("DecreaseAmount", "MDM2", "TP53"))
    assert "opposite sign" in report.direction_check(r, st("Inhibition", "TP53", "MDM2"))
    assert report.direction_check(r, {"type": "Complex", "members": [{"name": "MDM2"}, {"name": "TP53"}]}) is None


def test_majority_vote():
    v = lambda *x: [{"verdict": a} for a in x]
    assert verifier.majority(v("supports", "supports", "partial")) == "supports"
    assert verifier.majority(v("supports", "partial", "does_not_support")) == "partial"
    assert verifier.majority(v("partial")) == "partial"


def test_cues_fire():
    it = {"agents": ["EGFR", "RAD51"], "text": "EGFR-RAD51 fusions may not be targetable."}
    c = verifier.cues(it)
    assert "hedging" in c and "negation" in c and "fusion" in c
    assert verifier.cues({"agents": ["A"], "text": "A binds B."}) == ""
