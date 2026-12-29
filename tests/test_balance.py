from radproof.balance import weights

def test_only_patients_with_findings_and_rare_ones_weigh_more():
    texts = ["Small effusion."] * 4 + ["Rib fracture."] + ["No pleural effusion."]
    w = weights([{"id": i, "train_findings": t, "train_impression": ""} for i, t in enumerate(texts)])
    assert set(w) == {0, 1, 2, 3, 4} and w[4] > w[0]
