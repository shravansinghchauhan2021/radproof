from radproof.data import clean, sentences, split, without_hidden_words

def test_hidden_words():
    assert clean("Normal chest x-XXXX.") == "Normal chest x-ray."
    assert clean("There are no XXXX of effusion .") == "There are no of effusion."
    assert without_hidden_words("There are no XXXX of effusion. Heart is normal.") == "Heart is normal."

def test_list_numbers_are_removed_but_measurements_stay():
    assert clean("1. No effusion. 2. Nodule of 5 mm.") == "No effusion. Nodule of 5 mm."

def test_sentences():
    assert sentences("Heart size is 1.5 times normal. No effusion.") == ["Heart size is 1.5 times normal.", "No effusion."]

def test_split_is_fixed_and_has_no_overlap():
    items = [{"id": i, "labels": ["normal"] if i % 3 == 0 else ["x"], "train_findings": "a", "train_impression": "b"} for i in range(300)]
    s = split(items)
    assert s == split(items)
    assert sorted(x["id"] for v in s.values() for x in v) == list(range(300))
    assert [len(s[k]) for k in ("train", "dev", "test")] == [210, 30, 60]
