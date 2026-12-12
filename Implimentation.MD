Implementation: Aligning Chess Openings with Affine-Gap Sequence Alignment

Author: Abigail Ackor, BINF6251

Files
Implimentation.py: Gotoh affine-gap alignment, k-nearest-neighbor classification, and leave-one-out evaluation on a small hand-made opening database. Run with python Implimentation.py.
tests.py: test suite using assert. Run with python tests.py to get a single PASS or FAIL line (it also works with pytest tests.py).
Changes from CONCEPT.md

This is a prototype, so some parts of the concept are simplified or not built yet.

Number of neighbors: k = 1 instead of k = 5

CONCEPT.md planned k-NN with k = 5. classify supports any k, but the prototype runs with k = 1. The prototype database has only 2 games per opening, so in leave-one-out each game has exactly one same-opening neighbor left. With k = 5, every vote would include all 5 remaining games, and the other two openings would always outvote the correct one, so accuracy would measure the dataset size and not the alignment. k = 5 will be used once the Lichess data is loaded and each ECO volume has many games.

Tie-breaking rules (new)

Ties are common with the simple +1/−1 scoring and short sequences. In the first version of the prototype, e4 e5 Nf3 Nc6 scored 0 against both a Sicilian and the other Open Game, and the code silently kept whichever came first in the list, which misclassified it. The rules are now:

Equal alignment scores are ranked by the longer shared opening prefix (moves in common before the games first differ), because the first moves are what define an opening. If that is also tied, the earlier reference in the list wins, so results are reproducible.
Tied votes among the k neighbors go to the opening of the highest-ranked neighbor among the tied openings, as specified in CONCEPT.md.

With these rules, leave-one-out accuracy on the prototype is 6/6. The concept broke score ties by index only; the prefix rule was added because it uses chess information and not list order.

Other simplifications in the prototype
Scoring: match = +1, mismatch = −1 (the "simple" scheme). The concept uses +2 for a match and the chess-aware partial credit scheme, which is not implemented yet.
Gap penalties: stored as positive numbers and subtracted (gap_open = 2, gap_extend = 0.5). The concept stores them as negative numbers and adds them (−3 and −1). The math is equivalent; the default values will be updated to match the concept.
Move tokens: plain SAN moves ("e4") without the W:/B: color prefix. Colors are not compared yet.
Score vs. distance: neighbors are ranked by raw alignment score, not the normalized distance 1 − S / S_max. All prototype games are the same length, so the ranking is the same either way.
Data: a hand-made list of 6 openings in 3 families, not parsed Lichess PGN files.
Not yet built: traceback, the prefix baseline, the distance matrix, castling (O-O, O-O-O), and annotation stripping.
Testing

tests.py checks:

Hand-worked scores: identical sequences, one mismatch, and one affine gap of length 3.
That one long gap scores better than scattered gaps of the same total length (the reason for using Gotoh).
Properties that would indicate a bug: symmetry (score(A, B) = score(B, A)), self-score = length × match, and empty vs. non-empty = one gap.
Each tie-breaking rule, majority voting with k = 3, and 100% leave-one-out accuracy on the prototype.
Reflection

During the implementation of this code there were challenges with what lengths I wanted the algorithm to take from game analysis. It is currently still running on a sample hand-made database of some classic openings. My next step is to do data input and have it analyze more divergent samples of game structures.

I think that running this makes sure that the algorithms at their base function are working without having to parse through data structure and uploading.

When the tests are run, they report whether the expected output matches the output for the test data set.

There are still aspects that are missing, like the denotation for castling O-O and O-O-O. This will be what I try last once all other aspects of data upload are working due to its complexity and scoring, as well as the fact that it is usually not an important move in determining openings.

GENAI: Generative AI Claude (Opus 5.5) Anthropic was used to assist in the trouble shooting of the scoring system as well as the changes from k=5 to k=1 to ensure that products were not being weighed in a manor that would auto-select openings as defined above.
