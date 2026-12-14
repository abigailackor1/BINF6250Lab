"""
Abigail Ackor
BINF6251 Final Project Part 3: Implementation
"""

neg_inf = float("-inf")

# Scoring parameters for the alignment algorithm
match_score = 1
mismatch_score = -1
gap_open = 2
gap_extend = 0.5

# Number of neighbors that vote in k-NN classification.
# CONCEPT.md planned k=5, but the prototype database has only 2 games per
# opening, so in leave-one-out each game has just 1 same-opening neighbor.
# k=1 is used for the prototype; see IMPLEMENTATION.md.
k = 1

# Tiny chess opening database for testing purposes.
# Each entry is a tuple of (moves, opening_name).
references = [
    (["e4", "c5", "Nf3", "d6"],   "Sicilian"),
    (["e4", "c5", "Nc3", "Nc6"],  "Sicilian"),
    (["d4", "d5", "c4", "e6"],    "Queen's Gambit"),
    (["d4", "d5", "c4", "c6"],    "Queen's Gambit"),
    (["e4", "e5", "Nf3", "Nc6"],  "Open Game"),
    (["e4", "e5", "Bc4", "Nf6"],  "Open Game")
]


def move_score(move_a, move_b):
    """Score two moves using the match/mismatch parameters."""
    if move_a == move_b:
        return match_score
    else:
        return mismatch_score


def gotoh(seq1, seq2):
    """Gotoh algorithm for sequence alignment with affine gap penalties.
    Returns the best global alignment score."""
    len_seq1 = len(seq1)
    len_seq2 = len(seq2)

    # Initialize matrices
    M = [[neg_inf] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]
    Ix = [[neg_inf] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]
    Iy = [[neg_inf] * (len_seq2 + 1) for _ in range(len_seq1 + 1)]

    # Initialize first row and column
    # M can't end in an aligned pair at row 0 or column 0, so those stay neg_inf
    M[0][0] = 0
    for i in range(1, len_seq1 + 1):
        Ix[i][0] = -gap_open - (i - 1) * gap_extend

    for j in range(1, len_seq2 + 1):
        Iy[0][j] = -gap_open - (j - 1) * gap_extend

    # Fill matrices
    for i in range(1, len_seq1 + 1):
        for j in range(1, len_seq2 + 1):
            score = move_score(seq1[i - 1], seq2[j - 1])
            M[i][j] = max(M[i - 1][j - 1] + score,
                          Ix[i - 1][j - 1] + score,
                          Iy[i - 1][j - 1] + score)
            Ix[i][j] = max(M[i - 1][j] - gap_open, Ix[i - 1][j] - gap_extend)
            Iy[i][j] = max(M[i][j - 1] - gap_open, Iy[i][j - 1] - gap_extend)

    # The final score is the maximum of the three matrices at the bottom-right corner
    final_score = max(M[len_seq1][len_seq2],
                      Ix[len_seq1][len_seq2],
                      Iy[len_seq1][len_seq2])

    return final_score


def common_prefix_length(seq1, seq2):
    """Count how many opening moves two games share before they first differ."""
    length = 0
    for move_a, move_b in zip(seq1, seq2):
        if move_a != move_b:
            break
        length += 1
    return length


def classify(test_moves, references, k=k):
    """k-nearest-neighbor classification of a sequence of moves.
    Returns the predicted opening name and the score of the best neighbor
    with that opening.

    Tie-breaking rules:
      1. Neighbors with equal alignment scores are ranked by the longer
         shared opening prefix (in an opening, the earliest moves define it),
         then by their position in the reference list so results are
         reproducible.
      2. If the k neighbors' votes tie between openings, the opening of the
         highest-ranked neighbor among the tied openings wins
         (the rule from CONCEPT.md).
    """
    ranked = []
    for position, (ref_moves, opening_name) in enumerate(references):
        score = gotoh(test_moves, ref_moves)
        prefix = common_prefix_length(test_moves, ref_moves)
        ranked.append((score, prefix, position, opening_name))

    # Highest score first, then longest prefix, then earliest position
    ranked.sort(key=lambda entry: (-entry[0], -entry[1], entry[2]))
    neighbors = ranked[:k]

    votes = {}
    for score, prefix, position, opening_name in neighbors:
        votes[opening_name] = votes.get(opening_name, 0) + 1
    top_votes = max(votes.values())
    tied_openings = [name for name, count in votes.items() if count == top_votes]

    # Neighbors are already in rank order, so the first one with a tied
    # opening decides the vote tie (or is simply the winner if there's no tie)
    for score, prefix, position, opening_name in neighbors:
        if opening_name in tied_openings:
            return opening_name, score


def leave_one_out(references, k=k):
    """Classify each opening using all the other openings as references.
    Prints each prediction and returns the accuracy."""
    print(f"=== Leave-one-out classification (k={k}) ===")
    correct = 0

    for idx, (moves, true_opening) in enumerate(references):
        others = references[:idx] + references[idx + 1:]
        predicted, score = classify(moves, others, k)

        result = "correct" if predicted == true_opening else "WRONG"
        print(f"{' '.join(moves):<20} true: {true_opening:<15} "
              f"predicted: {predicted:<15} score: {score:<5} {result}")

        if predicted == true_opening:
            correct += 1

    accuracy = correct / len(references)
    print(f"\nAccuracy: {correct}/{len(references)} = {accuracy:.2f}")
    return accuracy


if __name__ == "__main__":
    leave_one_out(references)
