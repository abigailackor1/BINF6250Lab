"""
Abigail Ackor
BINF6251 Final Project Part 4: Test suite

Run with:   python test.py
(also works with pytest:  pytest test.py)
"""

import tempfile
from pathlib import Path

from Implementation import (gotoh, classify, classify_by_prefix, leave_one_out,
                            common_prefix_length, load_pgn, sample_per_volume,
                            references, match_score, mismatch_score,
                            gap_open, gap_extend)

SAMPLE = Path(__file__).parent / "Data" / "sample_openings.pgn"

SMALL_PGN = """[Event "ok"]
[ECO "B50"]

1. e4+ c5 2. Nf3 d6 3. d4 cxd4 4. Nxd4 Nf6 5. Nc3 a6 *

[Event "no eco"]
[ECO "?"]

1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. Bg5 Be7 *

[Event "too short"]
[ECO "A00"]

1. g3 d5 *
"""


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
    assert leave_one_out(references, k=1, verbose=False) == 1.0


def test_affine_long_gap_cheaper_than_linear():
    # A 4-move gap costs 2 + 3*0.5 = 3.5 with affine gaps; with a linear
    # penalty of 2 per move it would cost 8
    score = gotoh(["e4", "c5", "Nf3", "d6", "Nc3", "a6", "d4"], ["e4", "c5", "d4"])
    assert score == 3 * match_score - (gap_open + 3 * gap_extend)


def test_prefix_baseline():
    refs = [(["e4", "c5", "Nf3"], "Sicilian"), (["e4", "e5", "Nf3"], "Open Game")]
    assert classify_by_prefix(["e4", "e5", "Bc4"], refs) == "Open Game"


# ---------------- Real data ----------------

def test_load_pgn_reads_moves_and_eco_volume():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "games.pgn"
        path.write_text(SMALL_PGN)
        games = load_pgn(path, plies=6, min_plies=4)
    # "no eco" and "too short" are skipped; check mark on e4+ is dropped
    assert games == [(["e4", "c5", "Nf3", "d6", "d4", "cxd4"], "B")]


def test_castling_is_read_and_matched():
    # python-chess writes castling as O-O / O-O-O; a castle that gives check
    # (O-O+) must lose the "+" so it still matches a plain O-O
    pgn = """[ECO "C50"]

1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. O-O Nf6 5. d3 O-O *

[ECO "D06"]

1. d4 d5 2. Nc3 Nc6 3. Bf4 Bf5 4. Qd2 Qd7 5. O-O-O O-O-O *
"""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "castle.pgn"
        path.write_text(pgn)
        games = load_pgn(path, plies=10, min_plies=4)
    assert games[0][0][6] == "O-O" and games[0][0][9] == "O-O"
    assert games[1][0][8:10] == ["O-O-O", "O-O-O"]
    # Kingside matches kingside; kingside vs queenside is a mismatch
    assert gotoh(["e4", "O-O"], ["e4", "O-O"]) == 2 * match_score
    assert gotoh(["e4", "O-O"], ["e4", "O-O-O"]) == match_score + mismatch_score


def test_sample_per_volume_is_balanced():
    games = [(["e4"], v) for v in "ABCDE" for _ in range(10)]
    sample = sample_per_volume(games, 4)
    assert sorted(label for _, label in sample) == sorted("ABCDE" * 4)
    assert sample == sample_per_volume(games, 4)   # same seed, same sample


def test_sample_data_file_loads():
    games = load_pgn(SAMPLE)
    assert len(games) == 200
    assert {label for _, label in games} == set("ABCDE")


def test_real_data_well_above_chance():
    # 10 openings per volume keeps the test fast; chance is 0.20
    games = sample_per_volume(load_pgn(SAMPLE), 10)
    assert leave_one_out(games, k=5, verbose=False) > 0.6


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
