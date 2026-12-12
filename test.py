"""
Abigail Ackor
BINF6251 Final Project Part 3: Test suite

Run with:   python tests.py
(also works with pytest:  pytest tests.py)
"""

from Implimentation import (gotoh, classify, leave_one_out, common_prefix_length,
                            references, match_score, mismatch_score,
                            gap_open, gap_extend)


# ---------------- Alignment scores worked out by hand ----------------

def test_identical_sequences():
    # 3 matches
    assert gotoh(["e4", "c5", "Nf3"], ["e4", "c5", "Nf3"]) == 3 * match_score


def test_one_mismatch():
    # 2 matches + 1 mismatch
    assert gotoh(["e4", "c5", "Nf3"], ["e4", "c5", "Nc3"]) == \
        2 * match_score + mismatch_score


def test_affine_gap():
    # Best alignment:  e4  c5  Nf3  d6  d4
    #                  e4  -   -    -   d4
    # 2 matches + one gap of length 3 = 2 - (2 + 2*0.5) = -1
    assert gotoh(["e4", "c5", "Nf3", "d6", "d4"], ["e4", "d4"]) == \
        2 * match_score - (gap_open + 2 * gap_extend)


def test_one_long_gap_beats_scattered_gaps():
    # Same total gap length (2): one block of 2 vs two separate gaps of 1
    one_block = gotoh(["a", "b", "c", "d"], ["a", "d"])
    scattered = gotoh(["a", "b", "c", "d", "e"], ["a", "c", "e"])
    assert one_block > scattered


# ---------------- Properties that indicate bugs if broken ----------------

def test_symmetry():
    for moves_a, _ in references:
        for moves_b, _ in references:
            assert gotoh(moves_a, moves_b) == gotoh(moves_b, moves_a)


def test_self_score():
    for moves, _ in references:
        assert gotoh(moves, moves) == len(moves) * match_score


def test_empty_vs_sequence_is_one_gap():
    assert gotoh([], ["e4", "e5"]) == -(gap_open + gap_extend)


def test_common_prefix_length():
    assert common_prefix_length(["e4", "e5", "Nf3"], ["e4", "e5", "Bc4"]) == 2
    assert common_prefix_length(["e4"], ["d4"]) == 0


# ---------------- Classification and tie-breaking ----------------

def test_score_tie_broken_by_shared_prefix():
    # "e4 e5 Nf3 Nc6" scores 0 against BOTH references below.
    # It shares 2 opening moves with the Open Game and only 1 with the
    # Sicilian, so the tie-breaker must pick Open Game.
    refs = [(["e4", "c5", "Nc3", "Nc6"], "Sicilian"),
            (["e4", "e5", "Bc4", "Nf6"], "Open Game")]
    predicted, _ = classify(["e4", "e5", "Nf3", "Nc6"], refs, k=1)
    assert predicted == "Open Game"


def test_full_tie_broken_by_list_order():
    # Same score and same prefix -> the earlier reference wins
    refs = [(["d4", "x"], "First"), (["d4", "y"], "Second")]
    predicted, _ = classify(["d4", "z"], refs, k=1)
    assert predicted == "First"


def test_vote_tie_goes_to_nearest_tied_opening():
    # k=2 gives one vote each; the closer neighbor's opening wins
    refs = [(["e4", "e5", "Nf3"], "Far"), (["e4", "e5", "Bc4"], "Near")]
    predicted, _ = classify(["e4", "e5", "Bc4"], refs, k=2)
    assert predicted == "Near"


def test_majority_vote_with_k3():
    refs = [(["d4", "d5", "c4"], "QG"),
            (["d4", "d5", "Nf3"], "QG"),
            (["d4", "d5", "c4", "e6"], "Other")]
    predicted, _ = classify(["d4", "d5", "c4"], refs, k=3)
    assert predicted == "QG"


def test_leave_one_out_prototype_accuracy():
    assert leave_one_out(references, k=1) == 1.0


# ---------------- Runner ----------------

if __name__ == "__main__":
    tests = [func for name, func in list(globals().items())
             if name.startswith("test_") and callable(func)]
    failed = []
    for test in tests:
        try:
            test()
        except AssertionError:
            failed.append(test.__name__)

    print()
    if failed:
        print(f"FAIL: {len(failed)} of {len(tests)} tests failed")
        for name in failed:
            print(f"  - {name}")
    else:
        print(f"PASS: all {len(tests)} tests passed")