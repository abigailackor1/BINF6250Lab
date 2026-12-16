# Aligning Chess Openings with Affine-Gap Sequence Alignment

**Author:** Abigail Ackor · BINF6251 Final Project · Fall 2026

A chess game is a sequence of moves, the way a gene is a sequence of nucleotides. This project borrows a sequence-alignment algorithm from bioinformatics and applies it to chess openings to ask:

> **Can affine-gap sequence alignment of chess opening moves identify a game's opening family (its ECO volume, A through E), and does a chess-aware scoring scheme or affine gaps do better than linear gaps or simple prefix matching?**

**Short answer:** alignment works well above chance (about 0.93 accuracy vs. 0.20 chance), but on this dataset it never beat the simple prefix baseline, and neither affine gaps nor chess-aware scoring gave a consistent improvement. The Reflection section explains why I think that happened and what I would test next.

| | |
|---|---|
| **Algorithm class** | Dynamic programming for sequence alignment |
| **Algorithm** | Gotoh's affine-gap global alignment (Gotoh, 1982), with traceback |
| **Classification** | Leave-one-out k-nearest-neighbor (k = 5) |
| **Baseline** | Prefix matching (number of identical opening moves before the lines diverge) |
| **Data** | Opening lines in PGN format with ECO labels, from the Lichess opening table (CC0) |
| **Outputs** | Overall and per-volume accuracy, confusion matrices, a tuned comparison of scoring schemes, and aligned examples of misclassified openings |

### Why Gotoh?

Needleman-Wunsch charges the same penalty for every gap position, so a gap of length *k* costs *k* times the gap penalty. Gotoh's algorithm charges more to **open** a gap than to **extend** it, so one long gap is cheaper than several scattered gaps of the same total length. The idea was that this fits chess: players often insert or skip a short block of moves (a sideline) before returning to the main line, and affine gaps score that block as a single event. Setting the open and extend penalties equal reduces Gotoh to linear gaps, which gives a built-in comparison.

---

## Project Status

This section separates what was finished from what was attempted, deferred, or dropped, compared with the plan in `MD Files/Concept.md`.

### Completed

- **Gotoh affine-gap global alignment** with traceback, returning the score or the aligned sequences.
- **Two scoring schemes.** "Simple" (match +1, mismatch −1) and "chess" (from the concept: identical move +2; same piece and same square +1; same piece *or* same square 0; otherwise −1).
- **Color tokens** (`W:e4`, `B:c5`), with −2 for aligning a White move to a Black move.
- **Normalized distance** 1 − S / S_max, so openings of different lengths are compared fairly.
- **Leave-one-out k-NN classification** with deterministic tie-breaking, plus the prefix baseline.
- **Evaluation outputs:** overall accuracy, per-volume accuracy for both methods, and 5 × 5 confusion matrices.
- **Gap-penalty tuning** on a 30% dev split, with evaluation on the held-out 70%, comparing five configurations.
- **Error inspection** that prints misclassified openings aligned against their nearest neighbor.
- **PGN loading** with ECO filtering, balanced sampling per volume, and castling support.
- **33 tests,** including a comparison against Biopython's aligner.

### Attempted, but did not work as hoped

- **Chess-aware scoring and affine gaps.** Both are implemented and evaluated. Neither gave a consistent accuracy gain over simple linear-gap alignment, and none of the alignment settings beat the prefix baseline (see Results).
- **Rating filter (`--min-rating`).** Implemented and tested on a small hand-written PGN. It is not used in the results, because the opening table has no player ratings.

### Deferred

- **Real played games** from the Lichess game database. The loader reads the same PGN format, but I did not download and process a monthly database file. This is the most important next step (see Reflection).
- **Speed-ups** (NumPy, or the two-row memory trick in the concept). Pure Python with caching was fast enough for these dataset sizes.

### Not completed / dropped

- **UPGMA and neighbor-joining trees** from the original proposal. These were dropped when the project moved to Gotoh plus nearest-neighbor classification, because the project had to use an algorithm related to, but different from, the ones taught in the course.
- **Repeated splits with confidence intervals.** I checked three extra split seeds by hand (see Results), but did not build formal uncertainty estimates.

---

## Repository Contents

```
BINF6250Lab/
├── Implementation.py          # Alignment, scoring, k-NN, evaluation, PGN loading, command-line program
├── test.py                    # 33 tests
├── build_sample_data.py       # Rebuilds the PGN files from the Lichess opening table
├── requirements.txt           # Python dependencies
├── Data/
│   ├── sample_openings.pgn    # 200 opening lines, 40 per ECO volume (Quick Start input)
│   └── all_openings.pgn       # All 2,409 opening lines with at least 8 half-moves
└── MD Files/
    ├── proposalfinal.md       # Project proposal (Part 1)
    ├── Concept.md             # Algorithm design, pseudocode, inputs/outputs (Part 2)
    ├── Implementation.MD      # Prototype notes and changes from the concept (Part 3)
    └── Final_Reflection.MD    # Earlier draft of the final write-up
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

This installs `chess` (python-chess, for reading PGN files), `pytest`, and `biopython`. Biopython is optional and is only used by one test that compares scores against a standard tool.

---

## Quick Start

From the repository's top folder:

```bash
python Implementation.py Data/sample_openings.pgn
```

This loads 200 labeled opening lines, keeps the first 12 half-moves of each, and classifies every line by leave-one-out against the other 199. It uses the simple scheme, plain moves, and the original gap penalties (open 2, extend 0.5). It takes about 5 seconds and gives the same result every run.

**Expected output:**

```
Loaded 200 openings from Data/sample_openings.pgn {'A': 40, 'B': 40, 'C': 40, 'D': 40, 'E': 40}
Leave-one-out, k = 5, first 12 plies, chance = 0.20

Gotoh alignment + 5-NN accuracy: 0.925
Prefix baseline accuracy:          0.935

Accuracy by ECO volume:  Gotoh  Prefix
  A:                     0.78    0.97
  B:                     1.00    1.00
  C:                     0.97    1.00
  D:                     0.90    0.85
  E:                     0.97    0.85

Gotoh confusion matrix (rows = true volume, columns = predicted)
         A   B   C   D   E
  A:    31   0   0   3   6
  B:     0  40   0   0   0
  C:     0   1  39   0   0
  D:     1   0   1  36   2
  E:     0   0   0   1  39

Prefix confusion matrix (rows = true volume, columns = predicted)
         A   B   C   D   E
  A:    39   0   0   1   0
  B:     0  40   0   0   0
  C:     0   0  40   0   0
  D:     3   0   0  34   3
  E:     1   0   0   5  34
```

### Built-in example

Running the script with no file uses a tiny hand-made set of 6 openings in 3 families (k = 1). It's a quick check that alignment and classification work before loading real data:

```bash
python Implementation.py
```

**Expected output:**

```
=== Leave-one-out classification (k=1) ===
e4 c5 Nf3 d6         true: Sicilian        predicted: Sicilian        score: 0     correct
e4 c5 Nc3 Nc6        true: Sicilian        predicted: Sicilian        score: 0     correct
d4 d5 c4 e6          true: Queen's Gambit  predicted: Queen's Gambit  score: 2     correct
d4 d5 c4 c6          true: Queen's Gambit  predicted: Queen's Gambit  score: 2     correct
e4 e5 Nf3 Nc6        true: Open Game       predicted: Open Game       score: 0     correct
e4 e5 Bc4 Nf6        true: Open Game       predicted: Open Game       score: 0     correct

Accuracy: 6/6 = 1.00
```

### Other commands

```bash
# Tune gap penalties and compare scoring schemes (about 20 seconds)
python Implementation.py Data/sample_openings.pgn --experiment

# Show misclassified Volume A openings aligned against their nearest neighbor
python Implementation.py Data/sample_openings.pgn --show-errors 5 --volume A

# Larger sample from the full opening table
python Implementation.py Data/all_openings.pgn --per-volume 100

# Tiny built-in example (6 hand-picked openings in 3 families, k = 1)
python Implementation.py

# Classify your own game(s); each game needs an ECO header
python Implementation.py Data/sample_openings.pgn --game my_game.pgn
```

| Option | Default | Meaning |
|---|---|---|
| `pgn` | *(none)* | PGN file of reference openings; leave out to run the built-in example |
| `--k` | 5 | Number of neighbors that vote |
| `--plies` | 12 | Half-moves kept per game |
| `--per-volume` | 40 | Lines sampled per ECO volume |
| `--experiment` | off | Tune gaps on a 30% dev split and compare five configurations on the other 70% |
| `--seed` | 42 | Seed for the `--experiment` split |
| `--show-errors N` | off | Print N misclassified openings with their alignments |
| `--volume` | *(all)* | With `--show-errors`, only show one ECO volume |
| `--min-rating` | *(none)* | Skip played games where either player is rated below this |
| `--game` | *(none)* | PGN of your own game(s) to classify |

---

## Results

All numbers below come from running the commands above. The commit includes the code to reproduce each one.

### 1. Main run (Quick Start)

Gotoh alignment reached **0.925** accuracy and the prefix baseline **0.935** (chance = 0.20). The difference is 2 openings out of 200, which is too small to say either method is better overall.

The per-volume results show a clearer pattern than the overall numbers:

- **Prefix is better on Volume A** (0.97 vs. 0.78). Of Gotoh's 9 Volume A errors, 6 were predicted as E and 3 as D.
- **Gotoh is better on Volumes D and E** (0.90 vs. 0.85 and 0.97 vs. 0.85). The prefix baseline mixes D and E up with each other more often.

### 2. Larger sample (`all_openings.pgn`, 100 per volume)

Gotoh reached 0.934 and prefix 0.964. Per volume, the pattern was the same: prefix was stronger on A (0.96 vs. 0.84), and Gotoh was slightly stronger on E (0.96 vs. 0.93).

### 3. Scoring-scheme experiment (`--experiment`)

Gap penalties were tuned on 60 openings (dev) and evaluated on the other 140 (test). This run used color tokens and normalized distance.

| Configuration | Tuned open | Tuned extend | Dev acc. | **Test acc.** | A | B | C | D | E |
|---|---|---|---|---|---|---|---|---|---|
| Prefix baseline | – | – | – | **0.929** | 0.93 | 1.00 | 1.00 | 0.86 | 0.86 |
| Simple, linear | 2 | 2 | 0.833 | **0.886** | 0.71 | 0.96 | 0.96 | 0.79 | 1.00 |
| Simple, affine | 3 | 2 | 0.850 | **0.857** | 0.68 | 0.96 | 0.93 | 0.71 | 1.00 |
| Chess, linear | 2 | 2 | 0.800 | **0.871** | 0.71 | 0.96 | 0.93 | 0.79 | 0.96 |
| Chess, affine | 4 | 2 | 0.817 | **0.836** | 0.71 | 0.93 | 0.89 | 0.75 | 0.89 |

One test opening is worth about 0.007 accuracy, so most of the gaps between alignment configurations are only a few openings.

**Robustness check.** I reran the experiment with split seeds 1, 2 and 3 (`--seed`):

- The **prefix baseline** was the best configuration every time (0.929–0.943).
- The four **alignment configurations** ranged from 0.836 to 0.900, and **their order changed from seed to seed.** For example, simple linear was the lowest alignment setting with seeds 1 and 2 and the highest with seed 3.
- The **tuned gap penalties also changed with the seed.** For example, the affine open penalty was 2, 3 or 4 depending on the split.

The test accuracies here are lower than in the main run. They are not directly comparable, because this run uses color tokens, normalized distance, and a smaller reference pool (140 instead of 200 openings).

### 4. Error inspection (`--show-errors 9 --volume A`)

Volume A errors fall into two groups.

**Move-order transpositions.** Some English Opening lines (1. c4) reach the same kind of position as a 1. d4 opening by a different move order. Alignment opens a gap at the start and matches the rest:

```
True A, predicted D; nearest neighbor is volume D
  this game: -     -     c4    e6    Nf3   Nf6   Nc3   c5    d4    cxd4  Nxd4  Nc6
  neighbor:  d4    Nf6   c4    e6    Nf3   d5    Nc3   c5    cxd5  Nxd5  e3    Nc6

True A, predicted E; nearest neighbor is volume E
  this game: -     -     c4    g6    Nc3   Bg7   g3    Nf6   Bg2   O-O   e4    d6    Nge2  e5
  neighbor:  d4    Nf6   c4    g6    Nc3   Bg7   -     -     -     -     e4    d6    Nge2  -
```

**Volume boundaries set by move order.** Some Volume A lines begin 1. d4 Nf6 2. Nf3, which shares its first moves with D and E openings. In several of these, the single nearest neighbor was in Volume A, but the other four votes went to D or E, so the 5-NN vote was wrong.

### What can and cannot be concluded

- **Can conclude:** the pipeline works. Accuracy is far above chance, the scores match Biopython, and the errors are explainable rather than random. On this dataset, prefix matching is at least as accurate as alignment overall, and clearly better on Volume A.
- **Cannot conclude:** whether affine gaps or chess-aware scoring help or hurt. Their differences are a few openings, and their order changes with the split. I also cannot conclude anything about played games, because none were tested.
- **Interpretation, not shown directly:** I think prefix matching wins mainly because ECO labels are assigned by matching opening move sequences. That gives the baseline a built-in advantage. The transposition examples support this for part of Volume A, but I have not measured how much of the total error is due to transpositions.

---

## Evidence of Correctness

**Tests (`python test.py` or `pytest test.py`, 33 tests):**

- **Hand-worked scores:** identical sequences, one mismatch, one affine gap of length 3, and a hand-checked traceback.
- **Invariants:** symmetry; self-score; an empty sequence scoring as one gap; one long gap beating scattered gaps; distances of 0 for identical games.
- **Traceback:** every alignment contains both games in order and re-scores to exactly the DP score (tested on 300 pairs of real openings).
- **Linear-gap check:** with gap_open = gap_extend, Gotoh equals an independent Needleman-Wunsch implementation (190 pairs).
- **Comparison to a standard tool:** scores match Biopython's `PairwiseAligner` with the same scoring (780 pairs in the test; 1,770 pairs, at two gap settings, checked during development).
- **Scoring and parsing:** move parsing (castling, promotion, captures, invalid tokens), chess-scheme partial credit, and color penalties.
- **Classification:** each tie-breaking rule, majority voting, and the confusion matrix counts.
- **Data handling:** PGN loading and filtering, the rating filter, balanced sampling, and the dev/test split (balanced, non-overlapping and reproducible).
- **Real data:** accuracy well above chance.

**Baseline comparison:** every method is far above chance (0.20), which is consistent with a working pipeline.

---

## Reflection

**1. The pivot away from the original algorithms.** My proposal used Needleman-Wunsch and neighbor-joining trees, but the project had to use an algorithm related to, and not the same as, the ones covered in class. I switched to Gotoh's affine-gap alignment and nearest-neighbor classification. This mattered because it changed what "success" meant: instead of checking whether a tree recovered ECO families, I was measuring classification accuracy against a baseline. I learned that changing the algorithm also means rethinking the evaluation, not just swapping out the code.

**2. Silent tie-breaking in the prototype.** With simple +1/−1 scoring and short sequences, many alignment scores were tied. In the first prototype, `e4 e5 Nf3 Nc6` scored the same against a Sicilian and an Open Game, and the code silently kept whichever came first in the list, so it was misclassified. I added a tie-break by the longer shared opening prefix, then list order, and wrote tests for each rule. The lesson was that ties are not an edge case in this problem, so the rule for breaking them has to be a deliberate, documented choice.

**3. k = 5 on a tiny dataset.** The prototype had only 2 openings per family. With k = 5, the other families always outvoted the correct one, so accuracy measured the dataset size rather than the alignment. I used k = 1 for the prototype and k = 5 once the real data had 40 openings per volume. I learned to check whether a parameter makes sense for the size of the data before reading anything into the results.

**4. The main unexpected result: alignment did not beat the baseline.** I expected affine gaps and chess-aware scoring to beat prefix matching, especially on openings with inserted sidelines. Instead, the prefix baseline was best in every split I tried, and neither affine gaps nor chess-aware scoring gave a consistent gain. The tuned penalties also changed from split to split.

I think there are three reasons:

- **The labels favor the baseline.** ECO codes are assigned by matching opening moves, so prefix matching is close to how the labels were created.
- **The data lacks what affine gaps are for.** Reference lines from opening theory rarely insert or skip moves, so the situation affine gaps are designed for barely appears.
- **Volume A transposes.** The error inspection shows Volume A lines transposing into D and E positions by a different move order. Alignment rewards these as near-matches, even though their ECO label depends on the first moves.

What I learned is that a method can be implemented correctly and still not help, if the data doesn't contain the kind of variation the method is designed to handle. The evaluation data has to be chosen with that in mind.

**Next steps, based on this evidence:**

1. **Test on real played games** from the Lichess database, filtered with `--min-rating`. Played games leave theory and insert moves in ways reference lines don't, so this is where affine gaps would have a chance to help.
2. **Compare positions, not just moves.** Represent each ply by the board position it reaches (for example, a simplified FEN). Transposed lines would then match even when the move order differs.
3. **Use repeated splits** with confidence intervals before claiming any difference between configurations, because single-split differences here are only a few openings.

---

## Limitations and Assumptions

- **Reference lines, not played games.** Every result here comes from the Lichess opening table.
- **Labels partly defined by move prefixes,** which favors the baseline (see Reflection).
- **Transpositions.** Alignment assumes move order matters, but the same position can be reached by different move orders.
- **Small dev set.** Tuning used 60 openings, so the chosen penalties are unstable.
- **Runtime.** Pure Python; leave-one-out compares every pair of openings, so time grows with the square of the number of openings.
- **Assumptions:** every game has a valid ECO code (A–E plus two digits) and at least 8 half-moves; only the main line is read; check marks are removed before moves are compared.

---

## References

- Gotoh, O. (1982). An improved algorithm for matching biological sequences. *Journal of Molecular Biology*, 162(3), 705–708.
- Lichess opening table (CC0): https://github.com/lichess-org/chess-openings
- Lichess open database (CC0): https://database.lichess.org
- python-chess: https://python-chess.readthedocs.io
- Biopython (`Bio.Align.PairwiseAligner`), used to check alignment scores: https://biopython.org
- pytest: https://pytest.org

## Acknowledgments

Peer reviewers in BINF6251 gave feedback on the prototype that led to the k-NN tie-breaking rules, the leave-one-out function, and the separate test file.

---

## Generative AI Disclosure

Claude (Anthropic), model Claude Opus 5.5, accessed through claude.ai, October–December 2026.

- **Proposal and concept (Parts 1–2):** brainstorming project ideas; expanding the proposal and `Concept.md`, including suggesting Gotoh's alignment and nearest-neighbor classification to replace algorithms covered in class; troubleshooting the pseudocode, complexity analysis, test plan, and pitfall log.
- **Prototype (Part 3):** guidance on pseudocode and Python errors (indentation, unused parameters, a Pylance type warning). Claude wrote the k-NN tie-breaking, the leave-one-out function, and the separate test file in response to peer review comments.
- **Final version (Part 4):** helped draft test cases for `test.py`, built the data files from the Lichess opening table, and helped debug the algorithm on the final dataset.

All project decisions and final content were reviewed and edited by the author.
