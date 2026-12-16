"""
Abigail Ackor
BINF6251 Final Project Part 4: Final Implementation

Gotoh affine-gap alignment of chess openings + k-nearest-neighbor
classification of each opening's ECO volume (A-E).

Usage:
    python Implementation.py                              # tiny built-in example
    python Implementation.py Data/sample_openings.pgn     # real opening data
    python Implementation.py Data/all_openings.pgn --per-volume 60 --k 5
    python Implementation.py Data/sample_openings.pgn --game my_game.pgn   # your own game
"""

import argparse
import random

neg_inf = float("-inf")

# Scoring parameters for the alignment algorithm
match_score = 1
mismatch_score = -1
gap_open = 2
gap_extend = 0.5

# Number of neighbors that vote in k-NN classification.
# k=5 (from CONCEPT.md) is used for the real data. The tiny built-in example
# has only 2 openings per family, so it uses k=1 (see Implementation.MD).
k = 5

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
    winner = next(entry for entry in neighbors if entry[3] in tied_openings)
    score, prefix, position, opening_name = winner
    return opening_name, score


def classify_by_prefix(test_moves, references):
    """Baseline: predict the opening of the reference that shares the most
    opening moves before the first difference (ties go to the earlier one).
    Shows how much accuracy comes from the first moves alone."""
    best_prefix, best_opening = -1, None
    for ref_moves, opening_name in references:
        prefix = common_prefix_length(test_moves, ref_moves)
        if prefix > best_prefix:
            best_prefix, best_opening = prefix, opening_name
    return best_opening


def leave_one_out(references, k=k, method="gotoh", verbose=True):
    """Classify each opening using all the other openings as references.
    method is "gotoh" (alignment + k-NN) or "prefix" (baseline).
    Prints each prediction if verbose and returns the accuracy."""
    if verbose:
        print(f"=== Leave-one-out classification (k={k}) ===")
    correct = 0

    for idx, (moves, true_opening) in enumerate(references):
        others = references[:idx] + references[idx + 1:]
        if method == "prefix":
            predicted, score = classify_by_prefix(moves, others), "-"
        else:
            predicted, score = classify(moves, others, k)

        if verbose:
            result = "correct" if predicted == true_opening else "WRONG"
            print(f"{' '.join(moves):<20} true: {true_opening:<15} "
                  f"predicted: {predicted:<15} score: {score:<5} {result}")

        if predicted == true_opening:
            correct += 1

    accuracy = correct / len(references)
    if verbose:
        print(f"\nAccuracy: {correct}/{len(references)} = {accuracy:.2f}")
    return accuracy


# ---------------- Real data ----------------

def load_pgn(path, plies=12, min_plies=8):
    """Read games from a PGN file into the same (moves, label) format as
    `references`. The label is the ECO volume (first letter of the ECO code,
    A-E). Keeps the first `plies` half-moves of each game and skips games
    with no valid ECO code or fewer than min_plies half-moves."""
    import chess.pgn   # only needed for real data: pip install chess

    games = []
    with open(path, encoding="utf-8") as handle:
        while True:
            game = chess.pgn.read_game(handle)
            if game is None:
                break
            eco = game.headers.get("ECO", "")
            if len(eco) != 3 or eco[0] not in "ABCDE" or not eco[1:].isdigit():
                continue
            board = game.board()
            moves = []
            for move in game.mainline_moves():
                if len(moves) == plies:
                    break
                moves.append(board.san(move).rstrip("+#"))   # drop check marks
                board.push(move)
            if len(moves) >= min_plies:
                games.append((moves, eco[0]))
    return games


def sample_per_volume(games, per_volume, seed=42):
    """Take the same number of games from each ECO volume so no family
    dominates the vote. Fixed seed so results are the same every run."""
    rng = random.Random(seed)
    sample = []
    for volume in "ABCDE":
        group = [g for g in games if g[1] == volume]
        sample.extend(rng.sample(group, min(per_volume, len(group))))
    return sample


def per_volume_accuracy(games, k=k):
    """Leave-one-out accuracy within each ECO volume (recall)."""
    results = {}
    for idx, (moves, true_volume) in enumerate(games):
        others = games[:idx] + games[idx + 1:]
        predicted, _ = classify(moves, others, k)
        hits, total = results.get(true_volume, (0, 0))
        results[true_volume] = (hits + (predicted == true_volume), total + 1)
    return {v: hits / total for v, (hits, total) in sorted(results.items())}


def classify_my_games(game_path, reference_path, k=k, plies=12):
    """Classify each game in game_path (for example, a game downloaded from
    chess.com) using every opening in reference_path as a reference, and
    compare the prediction with the game's own ECO code."""
    refs = load_pgn(reference_path, plies)
    my_games = load_pgn(game_path, plies, min_plies=1)
    if not my_games:
        print(f"No games with an ECO code found in {game_path}")
        return
    for moves, true_volume in my_games:
        predicted, score = classify(moves, refs, k)
        result = "correct" if predicted == true_volume else "different"
        print(f"Moves:      {' '.join(moves)}")
        print(f"ECO volume: {true_volume} (from the game file)")
        print(f"Predicted:  {predicted} (best score {score}, {k} nearest of "
              f"{len(refs)} reference openings) -> {result}\n")


def main():
    parser = argparse.ArgumentParser(description="Classify chess openings by ECO volume.")
    parser.add_argument("pgn", nargs="?", help="PGN file; leave out to run the tiny built-in example")
    parser.add_argument("--k", type=int, default=k, help="neighbors that vote (default 5)")
    parser.add_argument("--plies", type=int, default=12, help="half-moves kept per game (default 12)")
    parser.add_argument("--per-volume", type=int, default=40, help="games per ECO volume (default 40)")
    parser.add_argument("--game", help="PGN of your own game(s) to classify against the PGN references")
    args = parser.parse_args()

    if args.pgn is None:
        leave_one_out(references, k=1)
        return

    if args.game:
        classify_my_games(args.game, args.pgn, args.k, args.plies)
        return

    games = sample_per_volume(load_pgn(args.pgn, args.plies), args.per_volume)
    counts = {v: sum(g[1] == v for g in games) for v in "ABCDE"}
    print(f"Loaded {len(games)} openings from {args.pgn} {counts}")
    print(f"Leave-one-out, k = {args.k}, first {args.plies} plies, chance = 0.20\n")

    gotoh_acc = leave_one_out(games, k=args.k, verbose=False)
    prefix_acc = leave_one_out(games, method="prefix", verbose=False)
    print(f"Gotoh alignment + {args.k}-NN accuracy: {gotoh_acc:.3f}")
    print(f"Prefix baseline accuracy:          {prefix_acc:.3f}\n")
    print("Gotoh accuracy by ECO volume:")
    for volume, acc in per_volume_accuracy(games, args.k).items():
        print(f"  {volume}: {acc:.2f}")


if __name__ == "__main__":
    main()
