from radproof.mistakes import STATEMENTS
from radproof.second_look import apply, correct, count

LOW = {k: 0.1 for k in STATEMENTS}

def test_doubts_and_suggests():
    answer = {**LOW, "effusion": 0.9, "nodule": 0.4}
    assert apply({"nodule", "edema"}, answer, doubt=0.3, suggest=0.8) == {"nodule", "effusion"}

def test_default_cutoffs_leave_the_report_alone():
    assert count([({"edema"}, {"effusion"}, LOW)]) == {"found": 0, "missed": 1, "invented": 1, "f1": 0.0}

def test_rare_findings_need_stronger_evidence():
    assert abs(correct(0.8, 0.5) - 0.8) < 1e-9
    assert correct(0.8, 0.02) < 0.1
