from radproof.findings import NORMAL, score

def test_always_normal_finds_nothing():
    s = score([(NORMAL, "Small left effusion."), (NORMAL, "Lungs are clear.")])
    assert (s["found"], s["missed"], s["invented"], s["f1"]) == (0, 1, 0, 0.0)

def test_counts_found_missed_and_invented():
    s = score([("Left effusion. Rib fracture.", "Small left effusion. Scarring.")])
    assert (s["found"], s["missed"], s["invented"], s["f1"]) == (1, 1, 1, 0.5)
