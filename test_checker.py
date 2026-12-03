import json
from checker import check, key_facts, split_claims


def test_examples_match_expected_verdicts():
    for case in json.load(open("examples/cases.json")):
        verdicts = [r["verdict"] for r in check(case["reference"], case["answer"])]
        assert verdicts == case["expect"], case["name"]


def test_wrong_number_is_caught():
    ref = "Refunds are available within 30 days."
    assert check(ref, "Refunds are available within 90 days.")[0]["verdict"] == "unsupported"


def test_negation_flip_is_caught():
    ref = "Digital goods are not refundable."
    assert check(ref, "Digital goods are refundable.")[0]["verdict"] == "unsupported"


def test_helpers():
    assert key_facts("Pay $1,200 within 30 days") == {"$1200", "30"}
    assert len(split_claims("A is true, and B is true. C is true.")) == 3
