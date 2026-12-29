from radproof.mistakes import build, flip_side, mentions

def test_mentions_understands_no():
    assert mentions("No pleural effusion. Mild cardiomegaly.") == {"effusion": False, "cardiomegaly": True}

def test_flip_side():
    assert flip_side("Small left effusion.") == "Small right effusion."
    assert flip_side("Left and right opacities.") is None
    assert flip_side("The left ventricle is large.") is None

def reports(n=30):
    texts = ["Small left effusion."] * n + ["Healing rib fracture."] * n + ["Lungs are clear."] * n
    return [{"id": str(i), "findings": f, "impression": "x", "train_findings": f} for i, f in enumerate(texts)]

def test_wording_alone_gives_nothing_away():
    """Within each planted kind, every sentence is true exactly as often as it is false (sides: over the left/right pair)."""
    score = {}
    for r in build(reports(), 1):
        if r["kind"] in ("borrowed", "presence"):
            key = (r["kind"], r["sentence"])
            score[key] = score.get(key, 0) + (1 if r["label"] else -1)
    assert score and set(score.values()) == {0}

def test_planted_labels_agree_with_the_report():
    items = {x["id"]: x for x in reports()}
    for r in build(list(items.values()), 1):
        truth = mentions(items[r["id"]]["findings"])
        if r["kind"] == "borrowed" and r["label"] == 0:
            assert not any(truth.get(k) for k in mentions(r["sentence"]))
