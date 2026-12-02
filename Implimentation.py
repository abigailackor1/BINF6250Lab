"""
Abigail Ackor
BINF6251 Final Project Part 3: Implementation
"""

neg_inf = float("-inf")

"""Setting scoring parameters for the alignment algorithm."""
match_score = 1
mismatch_score = -1
gap_open = 2
gap_extend = 0.5

"""
Tiny chess opening database for testing purposes. Each entry is a tuple of (moves, opening_name)."""
references = [
    (["e4", "c5", "Nf3", "d6"],   "Sicilian"),
    (["e4", "c5", "Nc3", "Nc6"],  "Sicilian"),
    (["d4", "d5", "c4", "e6"],    "Queen's Gambit"),
    (["d4", "d5", "c4", "c6"],    "Queen's Gambit"),
    (["e4", "e5", "Nf3", "Nc6"],  "Open Game"),
    (["e4", "e5", "Bc4", "Nf6"],  "Open Game")
]

"""creating a function to score the moves based on the scoring parameters defined above."""
def move_score(move_a, move_b):
    if move_a == move_b:
        return match_score
    else:
        return mismatch_score

"""gotoh algorithm implementation for sequence alignment with affine gap penalties."""

def gotoh(seq1, seq2):
    len_seq1 = len(seq1)
    len_seq2 = len(seq2)

    # Initialize matrices
    M = [[0] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]
    Ix = [[neg_inf] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]
    Iy = [[neg_inf] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]

    # Initialize first row and column
    for i in range(1, len_seq1 + 1):
        M[i][0] = -gap_open - (i - 1) * gap_extend
        Ix[i][0] = -gap_open - (i - 1) * gap_extend
        Iy[i][0] = neg_inf

    for j in range(1, len_seq2 + 1):
        M[0][j] = -gap_open - (j - 1) * gap_extend
        Iy[0][j] = -gap_open - (j - 1) * gap_extend
        Ix[0][j] = neg_inf

    # Fill matrices
    for i in range(1, len_seq1 + 1):
        for j in range(1, len_seq2 + 1):
            score = move_score(seq1[i - 1], seq2[j - 1])
            M[i][j] = max(M[i - 1][j - 1] + score, Ix[i - 1][j - 1] + score, Iy[i - 1][j - 1] + score)
            Ix[i][j] = max(M[i - 1][j] - gap_open, Ix[i - 1][j] - gap_extend)
            Iy[i][j] = max(M[i][j - 1] - gap_open, Iy[i][j - 1] - gap_extend)

    # The final score is the maximum of the three matrices at the bottom-right corner
    final_score = max(M[len_seq1][len_seq2], Ix[len_seq1][len_seq2], Iy[len_seq1][len_seq2])
    
    return final_score


def sanitiy_check(seq):

   # Test 1: identical sequences -> 3 matches
    score = gotoh(["e4", "c5", "Nf3"], ["e4", "c5", "Nf3"])
    expected = 3 * match_score
    print(f"Test 1 (identical):   got {score}, expected {expected} ->",
          "PASS" if score == expected else "FAIL")

    # Test 2: one mismatch -> 2 matches + 1 mismatch
    score = gotoh(["e4", "c5", "Nf3"], ["e4", "c5", "Nc3"])
    expected = 2 * match_score + 1 * mismatch_score
    print(f"Test 2 (mismatch):    got {score}, expected {expected} ->",
          "PASS" if score == expected else "FAIL")

    # Test 3: affine gap. Best alignment is
    #   e4  c5  Nf3  d6  d4
    #   e4  -   -    -   d4
    # = 2 matches + one gap of length 3 = 2 - (2 + 2*0.5) = -1
    score = gotoh(["e4", "c5", "Nf3", "d6", "d4"], ["e4", "d4"])
    expected = 2 * match_score - (gap_open + 2 * gap_extend)
    print(f"Test 3 (affine gap):  got {score}, expected {expected} ->",
          "PASS" if score == expected else "FAIL")
    print()


    """Function to find the best matching opening from the reference database for a given sequence of moves.
    It returns the name of the best matching opening and its score."""

    def classify(test_moves, references):
        best_score = neg_inf
        best_opening = None

        for ref_moves, opening_name in references:
            score = gotoh(test_moves, ref_moves)
            if score > best_score:
                best_score = score
                best_opening = opening_name

        return best_opening, best_score