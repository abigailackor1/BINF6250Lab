# Aligning Chess Openings with Affine-Gap Sequence Alignment

**Author:** Abigail Ackor · BINF6251 Final Project · Fall 2026

A chess game is a sequence of moves, the way a gene is a sequence of nucleotides. This project borrows a sequence-alignment algorithm from bioinformatics and applies it to chess openings to ask:

> **Can affine-gap sequence alignment of chess opening moves identify a game's opening family (its ECO volume, A through E)?**

| | |
|---|---|
| **Algorithm class** | Dynamic programming for sequence alignment |
| **Algorithm** | Gotoh's affine-gap global alignment (Gotoh, 1982) |
| **Classification** | Leave-one-out k-nearest-neighbor (k = 5) on alignment scores |
| **Baseline** | Prefix matching (number of identical opening moves before the lines diverge) |
| **Data** | Opening lines in PGN format with ECO labels, from the Lichess opening table (CC0) |
| **Output** | Overall accuracy for alignment and for the baseline, plus accuracy within each ECO volume |

### Why Gotoh?

Needleman-Wunsch charges the same penalty for every gap position, so a gap of length *k* costs *k* times the gap penalty. Gotoh's algorithm charges more to **open** a gap than to **extend** it, so one long gap is cheaper than several scattered gaps of the same total length. That fits chess well: players often insert or skip a short block of moves (a sideline) before returning to the main line, and affine gaps score that block as a single event. The cost is three DP matrices instead of one.

---

## Repository Contents

```
BINF6250Lab/
├── Implementation.py          # Gotoh alignment, k-NN classification, PGN loading, command-line program
├── test.py                    # 20 tests (hand-worked scores, invariants, tie-breaking, data loading, accuracy)
├── build_sample_data.py       # Rebuilds the PGN files from the Lichess opening table
├── requirements.txt           # Python dependencies
├── Data/
│   ├── sample_openings.pgn    # 200 opening lines, 40 per ECO volume (Quick Start input)
│   └── all_openings.pgn       # All 2,409 opening lines with at least 8 half-moves
└── MD Files/
    ├── proposalfinal.md       # Project proposal
    ├── Concept.md             # Algorithm design, pseudocode, inputs/outputs
    ├── Implementation.MD      # Prototype notes and changes from the concept
    └── Final_Reflection.MD    # Final write-up
```

---

## Installation

Requires **Python 3.9 or newer** (tested with 3.12 and 3.13).

```bash
git clone https://github.com/abigailackor1/BINF6250Lab.git
cd BINF6250Lab
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

This installs `chess` (python-chess, for reading PGN files) and `pytest`.

---

## Quick Start

From the repository's top folder:

```bash
python Implementation.py Data/sample_openings.pgn
```

**What it does:** loads the 200 labeled opening lines, keeps the first 12 half-moves of each, classifies every line by leave-one-out against the other 199, and compares Gotoh alignment with the prefix baseline. It takes about 5–10 seconds.

**Expected output:**

```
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
```

Results are identical on every run because sampling uses a fixed seed.

### Other ways to run it

```bash
# Tiny built-in example (6 hand-picked openings in 3 families, k = 1)
python Implementation.py

# The full opening table, with more lines per volume
python Implementation.py Data/all_openings.pgn --per-volume 60 --k 5

# Classify your own game(s) against the reference openings
python Implementation.py Data/sample_openings.pgn --game my_game.pgn
```

| Option | Default | Meaning |
|---|---|---|
| `pgn` | *(none)* | PGN file of reference openings; leave out to run the built-in example |
| `--k` | 5 | Number of neighbors that vote |
| `--plies` | 12 | Half-moves kept per game |
| `--per-volume` | 40 | Lines sampled per ECO volume |
| `--game` | *(none)* | PGN of your own game(s) to classify; each game needs an `ECO` header so the prediction can be checked |

### Scoring parameters

Set at the top of `Implementation.py`: match = +1, mismatch = −1, gap open = 2, gap extend = 0.5 (gap penalties are stored as positive numbers and subtracted). A gap of length *k* costs `gap_open + (k − 1) × gap_extend`.

---

## Running the Tests

```bash
python test.py
```

Prints a single `PASS: all 20 tests passed` line (or the first failure). `pytest test.py` also works.

---

## Data

The PGN files are built from the [Lichess opening table](https://github.com/lichess-org/chess-openings) (CC0). Each row of that table is a named opening with its ECO code and defining moves; `build_sample_data.py` converts the rows into PGN games. To rebuild the data files:

```bash
git clone --depth 1 https://github.com/lichess-org/chess-openings
python build_sample_data.py chess-openings Data/sample_openings.pgn
python build_sample_data.py chess-openings Data/all_openings.pgn --per-volume 0
```

These are **reference lines from opening theory, not games people actually played.** Real games from the [Lichess game database](https://database.lichess.org) (CC0) use the same PGN format, so `load_pgn` can read them once decompressed, but the results reported here use the opening table only.

---

## Evidence of Correctness

**Tests (`test.py`):** alignment scores worked out by hand (identical sequences, one mismatch, one affine gap of length 3); one long gap scoring better than scattered gaps of the same total length; symmetry; self-score equal to length × match; an empty sequence scoring as one gap; castling (`O-O`, `O-O-O`, and `O-O+` with the check mark removed); each tie-breaking rule; majority voting with k = 3; PGN loading and filtering; balanced sampling; and accuracy well above chance on the real opening data.

**Baseline comparison:** Gotoh alignment (0.925) and the prefix baseline (0.935) are both far above chance (0.20), which rules out a broken pipeline.

**Tie-breaking:** equal alignment scores are ranked by the longer shared opening prefix (since the first moves define an opening), then by list order so results are reproducible. Tied votes among the k neighbors go to the opening of the highest-ranked tied neighbor.

---

## Limitations and Assumptions

- **The labels favor the baseline.** ECO codes are assigned by matching move sequences, so matching the first moves is close to how the labels were created. Alignment does not beat the baseline on this data; its advantage should appear when games insert or skip moves, which reference lines rarely do.
- **Reference lines, not played games.** Real games leave opening theory in ways these lines don't.
- **Transpositions.** Alignment assumes move order matters, but the same position can be reached through different move orders. Volume A (flank openings) has the lowest accuracy, largely because its lines transpose into other volumes.
- **Simple scoring.** Moves either match (+1) or don't (−1). The chess-aware partial-credit scheme from `Concept.md` is not implemented, and move colors aren't tracked.
- **Runtime.** Pure Python; each classification aligns against every other opening, so runtime grows with the square of the number of openings.
- **Assumptions:** every game has a valid ECO code (a letter A–E plus two digits) and at least 8 half-moves; only the main line is read; check marks are removed before moves are compared.

---

## References

- Gotoh, O. (1982). An improved algorithm for matching biological sequences. *Journal of Molecular Biology*, 162(3), 705–708.
- Lichess opening table: https://github.com/lichess-org/chess-openings
- Lichess open database: https://database.lichess.org
- python-chess: https://python-chess.readthedocs.io

---

## Generative AI Disclosure

Claude (Anthropic), model Claude Opus 5.5, accessed through claude.ai, October–December 2026.

- **Proposal and concept (Parts 1–2):** brainstorming project ideas; expanding the proposal and `Concept.md`, including suggesting Gotoh's alignment and nearest-neighbor classification to replace algorithms covered in class; troubleshooting the pseudocode, complexity analysis, test plan, and pitfall log.
- **Prototype (Part 3):** guidance on pseudocode and Python errors (indentation, unused parameters, a Pylance type warning). Claude wrote the k-NN tie-breaking, the leave-one-out function, and the separate test file in response to peer review comments.
- **Final version (Part 4):** advising on and helping draft test cases for `test.py`, building the data files from the Lichess opening table, and debugging the algorithm on the final dataset.

All project decisions and final content were reviewed by the author.
