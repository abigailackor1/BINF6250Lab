Aligning Chess Openings with Affine-Gap Sequence Alignment
Author: Abigail Ackor · BINF6251 Final Project · Fall 2026


Project overview:

A chess game is a sequence of moves, the way a gene is a sequence of nucleotides. This project treats chess openings as sequences and asks:

    Can affine-gap sequence alignment of chess opening moves identify a game's opening family (its ECO volume, A through E)?

    Algorithm class: dynamic programming for sequence alignment.

    Algorithm: Gotoh's affine-gap global alignment (Gotoh, 1982). Opening a gap costs more than extending it, so a short sideline of inserted moves is scored as one event. This needs three DP matrices instead of Needleman-Wunsch's one.

    Classification: each opening's ECO volume is predicted by its 5 nearest neighbors (highest alignment scores), using leave-one-out. A prefix baseline (most identical first moves) is reported alongside it for comparison.

    Data: opening lines in PGN format with ECO labels, from the Lichess opening table (CC0).

    Output: overall accuracy for alignment and for the baseline, and accuracy within each ECO volume.


Files Used: 

Implementation.py - Gotoh alignment, k-NN classification, PGN loading, and the command-line program
test.py	20 tests (hand-worked alignment scores, invariants, tie-breaking, data loading, real-data accuracy)
requirements.txt -  Python packages
Data/sample_openings.pgn - 200 opening lines, 40 per ECO volume (Quick Start input)
Data/all_openings.pgn - all 2,409 opening lines with at least 8 half-moves
build_sample_data.py - rebuilds the two PGN files from the Lichess table
MD Files/	proposal, concept, prototype notes, final reflection


Installation:

You need Python 3.9 or newer (tested with 3.13).

"""
bash

git clone https://github.com/abigailackor1/BINF6250Lab.git

cd BINF6250Lab

python3 -m venv .venv

source .venv/bin/activate    # Windows: .venv\Scripts\activate

pip install -r requirements.txt

"""

This installs chess (python-chess, for reading PGN files) and pytest.


Quick Start: 

From the repository's top folder:

"""
bash

python Implementation.py Data/sample_openings.pgn

"""

Input: Data/sample_openings.pgn, 200 opening lines labeled with their ECO codes.

What it does: keeps the first 12 half-moves of each line, classifies every line by leave-one-out against the other 199, and compares alignment with the prefix baseline. It takes about 5 seconds.

Expected output:

"""
Loaded 200 openings from Data/sample_openings.pgn {'A': 40, 'B': 40, 'C': 40, 'D': 40, 'E': 40}

Leave-one-out, k = 5, first 12 plies, chance = 0.20

Gotoh alignment + 5-NN accuracy: 0.925

Prefix baseline accuracy:          0.935


Gotoh accuracy by ECO volume:
  A: 0.78
  B: 1.00
  C: 0.97
  D: 0.90
  E: 0.97

"""

The results are the same every run (the sampling uses a fixed seed).

Run the Tests:

"""
python test.py
"""

pytest test.py also works for running this


Data"

The PGN files come from the Lichess opening table, https://github.com/lichess-org/chess-openings (CC0). 
Each row of the table is a named opening with its ECO code and defining moves; build_sample_data.py turns the rows into PGN games. To rebuild them:

"""
bash
git clone --depth 1 https://github.com/lichess-org/chess-openings
python build_sample_data.py chess-openings Data/sample_openings.pgn
python build_sample_data.py chess-openings Data/all_openings.pgn --per-volume 0
"""

These are reference lines from opening theory, not games people played. Real games from the Lichess database (https://database.lichess.org, CC0) are in the same PGN format, so load_pgn can read them once decompressed, but the results here use the opening table only.

Evidence of correctness:

Tests (test.py): alignment scores worked out by hand (identical, one mismatch, one affine gap), symmetry, self-score, the empty sequence scoring as one gap, castling (O-O, O-O-O, and O-O+ with the check mark removed), each tie-breaking rule, majority voting, PGN loading and filtering, balanced sampling, and accuracy well above given on real data. These were updated with the addition of the real game data and not just the simulated openings used in the development of the algorithms.

Baseline comparison: alignment (0.925) and the prefix baseline (0.935) are both far above chance (0.20), which rules out a broken pipeline.


Limitations and assumptions
The labels favor the baseline. ECO codes are assigned by matching move sequences, so matching the first moves is close to how the labels were made. Alignment does not beat the baseline on this data; its advantage would show up when games insert or skip moves, which reference lines rarely do.
Reference lines, not played games. Real games leave theory in ways these lines don't.
Transpositions. Alignment assumes move order matters, but the same position can be reached by different move orders. Volume A (flank openings) has the lowest accuracy, largely because its lines transpose into other volumes.
Simple scoring. Moves either match (+1) or don't (−1); there's no partial credit for similar moves, and colors aren't tracked.
Runtime. Pure Python; each classification aligns against every other opening, so time grows with the square of the number of openings.
Assumptions: games have a valid ECO code (letter A–E plus two digits) and at least 8 half-moves; only the main line is read; check marks are removed before comparing moves.




References
Gotoh, O. (1982). An improved algorithm for matching biological sequences. Journal of Molecular Biology, 162(3), 705–708.
Lichess opening table: https://github.com/lichess-org/chess-openings
python-chess: https://python-chess.readthedocs.io

Generative AI disclosure:

The draft below reflects how Claude was used in the conversations behind this project

Claude (Anthropic), model Claude Opus 5.5, accessed through claude.ai, October–December 2026.

How it was used in this project: 

- Proposal and concept (Parts 1–2): brainstorming project ideas; expanding the proposal and CONCEPT.md, including suggesting Gotoh's alignment and nearest-neighbor classification to replace algorithms covered in class; troubleshooting efforts within the pseudocode, complexity analysis, test plan and pitfall log.

- Prototype (Part 3): guidance on pseudocode and on Python errors (indentation, unused parameters, a Pylance type warning). Claude wrote the k-NN tie-breaking, the leave-one-out function and the separate test file in response to peer review comments.

- Final version (Part 4): Advising and help drafting encompasing test cases for test.py, built the data files from the Lichess opening table, assisted in debugging the final data set use of the algorithm


