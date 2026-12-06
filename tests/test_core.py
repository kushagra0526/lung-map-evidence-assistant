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
