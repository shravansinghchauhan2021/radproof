from radproof.checked import auroc

def test_auroc():
    row = lambda label, score: {"label": label, "score": score}
    assert auroc([row(1, 0.9), row(0, 0.1)]) == 1.0
    assert auroc([row(1, 0.5), row(0, 0.5)]) == 0.5
    assert auroc([row(1, 0.1), row(0, 0.9)]) == 0.0
