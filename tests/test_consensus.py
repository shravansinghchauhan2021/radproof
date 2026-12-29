from radproof.consensus import clean, overlap, pick

FACTS = {"a": [["lungs", "A", True], ["clear", "O", True]], "b": [["lungs", "A", True], ["clear", "O", True], ["effusion", "X", False]], "odd": [["tube", "A", False]]}

def test_overlap_is_f1():
    assert overlap(FACTS["a"], FACTS["a"]) == 1 and overlap(FACTS["a"], FACTS["odd"]) == 0
    assert overlap(FACTS["a"], FACTS["b"]) == 0.8 and overlap([], FACTS["a"]) == 0

def test_picks_the_most_agreed_draft():
    assert pick(["odd", "a", "b"], FACTS) in ("a", "b")
    assert pick(["odd", "b"], FACTS, pool=["a", "a"]) == "b"

def test_a_repeated_draft_supports_itself():
    assert pick(["odd", "a", "a"], FACTS) == "a"

def test_headings_are_removed():
    assert clean("Findings: Clear lungs.\nImpression: Normal.") == "Clear lungs. Normal."
