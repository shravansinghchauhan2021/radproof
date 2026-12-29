from radproof.real import rows_for

def test_right_and_wrong_claims():
    r = rows_for([{"id": "1", "written": "Findings: Small left effusion. No fracture. No pneumothorax.\nImpression: Cardiomegaly.",
                   "radiologist": "Left effusion. Healing rib fracture."}], "ai")
    assert {x["sentence"].strip(".").lower(): x["label"] for x in r} == {"small left effusion": 1, "no fracture": 0, "no pneumothorax": 1, "cardiomegaly": 0}
