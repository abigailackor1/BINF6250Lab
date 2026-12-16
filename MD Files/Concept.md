Aligning Chess Openings with
Affine-Gap Sequence Alignment
Author: Abigail Ackor BINF6251 


1.
Recap of Project:

Change Since PROPOSAL.md
The original proposal used Needleman-Wunsch alignment and neighbor-joining
trees. Because the project must use an algorithm that is related to, but not the same as, the
algorithms taught in the course, the core algorithm is now Gotoh's affine-gap global
alignment, and opening families are evaluated with nearest-neighbor classification
instead of tree-building. The data source and overall question are unchanged.

Research Question:

Can affine-gap sequence alignment of chess opening moves, using a chess-aware scoring
scheme, identify a game's opening family (its ECO volume, A through E) more accurately
than linear-gap alignment or simple prefix matching?

Algorithm and Algorithm Class:

The algorithm class is dynamic programming for sequence alignment. The algorithm is
Gotoh's affine-gap global alignment (Gotoh, 1982). It differs from Needleman-Wunsch in
how it scores gaps. Needleman-Wunsch charges the same penalty for every gap position,
so a gap of length k costs k times the gap penalty. Gotoh charges a larger penalty to open a
gap and a smaller penalty to extend it, so one long gap is cheaper than several scattered
gaps of the same total length. This requires three dynamic programming matrices instead of
one.

This fits chess because players often insert or skip a short block of moves, called a sideline,
before returning to the main line. That block is one event, and affine gaps score it as one
event rather than as several independent ones. Setting the open and extend penalties equal
reduces Gotoh to linear-gap scoring, which gives a built-in comparison and a correctness
check.

Data:

Rated standard chess games from the Lichess open database (CC0 license), in PGN text
format. Each game's opening, truncated to its first L half-moves (plies), is treated as a
sequence of move tokens. Lichess's ECO labels are used only for evaluation.

2. Inputs, Outputs, and Assumptions

Inputs:

pgn_path - Path to a PGN file (plain text, optionally .zst-compressed), one or
more games
L - Integer, number of plies to keep per game (default 24, i.e., 12 moves per
side)
MIN_PILES - Integer, minimum plies required to keep a game (default 8)
MIN_RATING - Integer, minimum rating for both players (default 1500)
per_volume -  Integer, number of games to sample per ECO volume (default 80)
scheme -  String, "simple" or "chess", the substitution scoring scheme
gap_open - Negative numbers, the score of the first gap position and of each
additional one (default −3 and −1)
gap_extended 
k - Integer, number of neighbors for classification (default 5)
seed -  Integer, random seed for sampling and splits

Within the algorithm, a game is represented as a list of move tokens. Each token is a string
of the form COLOR:SAN, where COLOR is W or B and SAN is the move in standard algebraic
notation, for example ["W:e4", "B:c5", "W:Nf3", "B:d6"]

Outputs:

alignment_score(A,B) - Float, optimal affine-gap global alignment score for two token lists
alignment_pair(A, B) - Two equal-length lists of tokens with "-" for gaps, returned only
when traceback is requested
D - N × N matrix of floats, pairwise distances between sampled games
predictions - List of predicted ECO volumes, one per game, from leave-one-out
k-nearest-neighbor classification
metrics - Overall accuracy, per-volume recall, and a 5 × 5 confusion matrix
for each configuration

Assumptions:

- Every token has exactly one colon, a color of W or B , and a SAN move containing either
a destination square ( a1– h8 ) or a castling symbol ( O-O , O-O-O ). Annotations such as
+ , # , ! , and ? are stripped before comparison.
- Colors alternate starting with White, so ply p (counting from 0) is White when p is even.
- ECO codes are one letter A–E followed by two digits. Games with missing or malformed
- ECO codes are excluded.
- Moves come from the game's main line only. Comments, engine evaluations, and
variations in the PGN are ignored (python-chess handles this during parsing).
- gap_open ≤ gap_extend < 0 , so opening a gap is never cheaper than extending one,
and the match score is positive.
- All substitution scores between same-color tokens are within [−1, +2], and cross-color
pairs score −2

3. Detailed Pseudocode

   Constants and Scoring:
CONSTANTS
    NEG_INF      = -infinity
    GAP          = "-"
    PIECES       = {"K", "Q", "R", "B", "N"}
    MATCH        = +2      # identical move
    NEAR_MATCH   = +1      # same piece, same destination, different notation (e.g., Nf3 vs Nxf3)
    PARTIAL      =  0      # same piece OR same destination
    MISMATCH     = -1      # different piece AND different destination
    CROSS_COLOR  = -2      # a White move aligned to a Black move
FUNCTION parse_move(token) -> MoveInfo
    # Edge case: malformed or unexpected tokens raise an error so the caller can skip the game.
    IF count(":" in token) != 1 THEN
        RAISE InvalidToken(token)
    color, san = split(token, ":")
    IF color NOT IN {"W", "B"} THEN
        RAISE InvalidToken(token)
    san = strip all trailing characters in {"+", "#", "!", "?"} from san
    IF san == "" THEN
        RAISE InvalidToken(token)
    IF san IN {"O-O", "O-O-O"} THEN
        # Castling: treated as a king move; the castle type acts as its destination
        RETURN MoveInfo(color=color, piece="K", dest=san, san=san)
    IF first character of san IN PIECES THEN
        piece = first character of san
    ELSE
        piece = "P"                         # pawn moves have no piece letter
    squares = all substrings of san matching pattern [a-h][1-8]
    IF squares is empty THEN
        RAISE InvalidToken(token)
    dest = last element of squares          # e.g., "Nbd2" -> "d2", "exd5" -> "d5", "e8=Q" -> "e8"
    RETURN MoveInfo(color=color, piece=piece, dest=dest, san=san)
FUNCTION substitution_score(a: MoveInfo, b: MoveInfo, scheme) -> number
    IF a.color != b.color THEN
        RETURN CROSS_COLOR
    IF a.san == b.san THEN
        RETURN MATCH
    IF scheme == "simple" THEN
        RETURN MISMATCH
    # scheme == "chess": partial credit, like a substitution matrix
    IF a.piece == b.piece AND a.dest == b.dest THEN
        RETURN NEAR_MATCH
    IF a.piece == b.piece OR a.dest == b.dest THEN
        RETURN PARTIAL
    RETURN MISMATCH
FUNCTION build_substitution_table(all_tokens, scheme) -> (token_to_id, SUB)
    # Precompute scores once so the inner DP loop is a table lookup.
    unique = sorted list of distinct tokens in all_tokens
    token_to_id = dictionary mapping unique[i] -> i
    info = [parse_move(t) FOR t IN unique]
    T = length(unique)
    SUB = T x T array
    FOR i FROM 0 TO T-1:
        FOR j FROM i TO T-1:
            SUB[i][j] = substitution_score(info[i], info[j], scheme)
            SUB[j][i] = SUB[i][j]           # scoring is symmetric
    RETURN token_to_id, SUB


Gotoh Affine-Gap Global Alignment:

The three matrices track which kind of column ends the alignment of A[0..i-1] with
B[0..j-1] :
M[i][j]: best score ending with A[i-1] aligned to B[j-1]
X[i][j]: best score ending with A[i-1] aligned to a gap (a gap in B)
Y[i][j]: best score ending with B[j-1] aligned to a gap (a gap in A)
A gap of length k costs gap_open + (k − 1) * gap_extend .
FUNCTION gotoh_align(A, B, SUB, gap_open, gap_extend, want_traceback) -> (score, alignedA, alignedB)
    # A, B: lists of integer token ids (lengths n, m)
    n = length(A);  m = length(B)
    # Edge case: both sequences empty
    IF n == 0 AND m == 0 THEN
        RETURN (0, [], [])
    # Allocate (n+1) x (m+1) matrices filled with NEG_INF
    M, X, Y = three (n+1) x (m+1) arrays of NEG_INF
    IF want_traceback THEN
        ptrM, ptrX, ptrY = three (n+1) x (m+1) arrays of state labels
    # Initialization
    M[0][0] = 0
    FOR i FROM 1 TO n:
        X[i][0] = gap_open + (i - 1) * gap_extend      # A[0..i-1] all against gaps
        ptrX[i][0] = "M" IF i == 1 ELSE "X"
    FOR j FROM 1 TO m:
        Y[0][j] = gap_open + (j - 1) * gap_extend      # B[0..j-1] all against gaps
        ptrY[0][j] = "M" IF j == 1 ELSE "Y"
    # Fill
    FOR i FROM 1 TO n:
        FOR j FROM 1 TO m:
            s = SUB[A[i-1]][B[j-1]]
            # Match/mismatch column: came from any state at (i-1, j-1)
            best, from = max_with_label( (M[i-1][j-1], "M"),
                                         (X[i-1][j-1], "X"),
                                         (Y[i-1][j-1], "Y") )
            M[i][j] = s + best
            ptrM[i][j] = from
            # Gap in B: open from M or Y, or extend X
            best, from = max_with_label( (M[i-1][j] + gap_open,   "M"),
                                         (X[i-1][j] + gap_extend, "X"),
                                         (Y[i-1][j] + gap_open,   "Y") )
            X[i][j] = best
            ptrX[i][j] = from
            # Gap in A: open from M or X, or extend Y
            best, from = max_with_label( (M[i][j-1] + gap_open,   "M"),
                                         (Y[i][j-1] + gap_extend, "Y"),
                                         (X[i][j-1] + gap_open,   "X") )
            Y[i][j] = best
            ptrY[i][j] = from
    score, state = max_with_label( (M[n][m], "M"), (X[n][m], "X"), (Y[n][m], "Y") )
    IF NOT want_traceback THEN
        RETURN (score, NONE, NONE)
    # Traceback
    i = n;  j = m;  outA = [];  outB = []
    WHILE i > 0 AND j > 0:
        IF state == "M" THEN
            append A[i-1] to outA;  append B[j-1] to outB
            state = ptrM[i][j];  i = i - 1;  j = j - 1
        ELSE IF state == "X" THEN
            append A[i-1] to outA;  append GAP to outB
            state = ptrX[i][j];  i = i - 1
        ELSE:  # state == "Y"
            append GAP to outA;  append B[j-1] to outB
            state = ptrY[i][j];  j = j - 1
    WHILE i > 0:                      # remaining A against gaps (left edge)
        append A[i-1] to outA;  append GAP to outB;  i = i - 1
    WHILE j > 0:                      # remaining B against gaps (top edge)
        append GAP to outA;  append B[j-1] to outB;  j = j - 1
    RETURN (score, reverse(outA), reverse(outB))
FUNCTION max_with_label(pairs...) -> (value, label)
    # Ties are broken in the order the pairs are listed (M before X before Y),
    # so results are deterministic and reproducible.
    RETURN the first pair whose value equals the maximum value

 The distance matrix only needs scores, not alignments.
gotoh_score(A, B, ...) follows the same recurrences but keeps only two rows of each
matrix (the previous row i-1 and the current row i ). Y[i][j] depends on Y[i][j-1] and
X[i][j-1] in the current row, so the current row is filled left to right. This reduces memory
per alignment from O(nm) to O(m). Traceback is used only for inspecting individual pairs
and in tests

Distance Between Two Games:

FUNCTION alignment_distance(A, B, SUB, gap_open, gap_extend) -> number
    IF length(A) == 0 AND length(B) == 0 THEN
        RETURN 0
    S = gotoh_score(A, B, SUB, gap_open, gap_extend)
    S_max = MATCH * max(length(A), length(B))   # score of a perfect self-alignment of the longer game
    RETURN 1 - S / S_max                        # 0 for identical games; larger = less similar
FUNCTION prefix_distance(A, B) -> number
    # Baseline: counts only identical opening moves before the first difference.
    IF length(A) == 0 AND length(B) == 0 THEN
        RETURN 0
    p = 0
    WHILE p < min(length(A), length(B)) AND A[p] == B[p]:
        p = p + 1
    RETURN 1 - p / max(length(A), length(B))


Loading and Expanding Games:

FUNCTION load_games(pgn_path, L, MIN_PLIES, MIN_RATING) -> list of Game
    games = []
    log = counters for each skip reason
    FOR each game_record streamed from pgn_path (using python-chess, one game at a time):
        headers = game_record.headers
        IF headers["Variant"] exists AND != "Standard" THEN  increment log.variant;  CONTINUE
        IF headers["Termination"] == "Abandoned" THEN        increment log.abandoned; CONTINUE
        IF any rating missing OR < MIN_RATING THEN           increment log.rating;    CONTINUE
        eco = headers["ECO"]
        IF eco does not match pattern [A-E][0-9][0-9] THEN    increment log.bad_eco;   CONTINUE
        tokens = []
        FOR p, move IN enumerate(main line moves of game_record):
            IF p >= L THEN BREAK
            color = "W" IF p is even ELSE "B"
            append color + ":" + SAN(move) to tokens
        IF length(tokens) < MIN_PLIES THEN                    increment log.too_short; CONTINUE
        TRY:
            parse_move(t) FOR each t IN tokens               # validate every token
        CATCH InvalidToken:
            increment log.invalid_token;  CONTINUE
        append Game(id=headers["Site"], tokens=tokens,
                    eco=eco, eco_volume=eco[0],
                    opening=headers["Opening"]) to games
    PRINT log
    RETURN games
FUNCTION stratified_sample(games, per_volume, seed) -> list of Game
    groups = games grouped by eco_volume
    sample = []
    FOR volume IN ["A", "B", "C", "D", "E"]:
        IF length(groups[volume]) < per_volume THEN
            WARN "volume", volume, "has only", length(groups[volume]), "games"
            take = groups[volume]
        ELSE
            take = random sample of per_volume games from groups[volume] using seed
        extend sample with take
    RETURN sample

Pairwise Distance Matrix:

FUNCTION build_distance_matrix(games, scheme, gap_open, gap_extend, method) -> D
    # method: "affine" (Gotoh) or "prefix" (baseline)
    token_to_id, SUB = build_substitution_table(all tokens in games, scheme)
    seqs = [ [token_to_id[t] FOR t IN g.tokens] FOR g IN games ]
    # Deduplicate: many games share the exact same opening, so align each distinct sequence once
    unique_seqs = list of distinct seqs (as tuples)
    index_of = for each game, the position of its sequence in unique_seqs
    U = length(unique_seqs)
    Du = U x U array of 0
    FOR u FROM 0 TO U-1:
        FOR v FROM u+1 TO U-1:          # symmetric: compute the upper triangle only
            IF method == "affine" THEN
                d = alignment_distance(unique_seqs[u], unique_seqs[v], SUB, gap_open, gap_extend)
            ELSE
                d = prefix_distance(unique_seqs[u], unique_seqs[v])
            Du[u][v] = d;  Du[v][u] = d
    N = length(games)
    D = N x N array
    FOR a FROM 0 TO N-1:
        FOR b FROM 0 TO N-1:
            D[a][b] = Du[index_of[a]][index_of[b]]
    RETURN D

 Leave-One-Out Nearest-Neighbor Classification:

FUNCTION knn_leave_one_out(D, labels, k) -> predictions
    N = length(labels)
    predictions = []
    FOR i FROM 0 TO N-1:
        others = [j FOR j FROM 0 TO N-1 IF j != i]
        sort others by (D[i][j], j)          # break distance ties by index for determinism
        neighbors = first k elements of others
        votes = count of labels[j] for j IN neighbors
        top = maximum vote count
        tied_labels = labels with vote count == top
        IF length(tied_labels) == 1 THEN
            predicted = the single tied label
        ELSE
            # Edge case: vote tie -> use the label of the nearest neighbor among the tied labels
            predicted = labels[first j IN neighbors WHERE labels[j] IN tied_labels]
        append predicted to predictions
    RETURN predictions

 Experiment Driver

FUNCTION run_experiment(pgn_path, params) -> results table
    games = load_games(pgn_path, params.L, params.MIN_PLIES, params.MIN_RATING)
    sample = stratified_sample(games, params.per_volume, params.seed)
    dev, test = split sample 30/70, stratified by eco_volume, using params.seed
    configs = [
        ("prefix baseline",  method="prefix"),
        ("simple, linear",   method="affine", scheme="simple", gap_open=g, gap_extend=g),
        ("simple, affine",   method="affine", scheme="simple", gap_open, gap_extend),
        ("chess, linear",    method="affine", scheme="chess",  gap_open=g, gap_extend=g),
        ("chess, affine",    method="affine", scheme="chess",  gap_open, gap_extend)
    ]
    # Tune gap penalties on dev only
    FOR each config that uses gap penalties:
        try a small grid, e.g., gap_open IN {-2, -3, -4, -5}, gap_extend IN {-0.5, -1, -2}
            (for linear configs, gap_open = gap_extend = g with g IN {-1, -2, -3})
        keep the setting with the highest dev leave-one-out accuracy
    # Final evaluation on test only, with tuned settings fixed
    FOR each config:
        D = build_distance_matrix(test, config...)
        preds = knn_leave_one_out(D, [g.eco_volume FOR g IN test], params.k)
        record accuracy, per-volume recall, confusion matrix
    RETURN results table 


4. Complexity and Bottlenecks

Gotoh does about three times the work per cell of Needleman-Wunsch, because each cell
updates three matrices, but the overall complexity is the same O(nm).

The all-pairs distance matrix dominates. With N = 400 games and L = 24 plies, there are
about 80,000 pairs, each filling 24 × 24 = 576 cells across three matrices, for roughly 1.4 ×
10⁸ cell updates per configuration. The tuning grid multiplies this by about a dozen settings.
In pure Python, with function-call overhead on every cell, this could take tens of minutes or
more per configuration. Performance becomes a real problem if L is increased to study later
moves, since time grows with L², or if N grows, since time grows with N².

Mitigations
Score-only alignment. Use gotoh_score (two rows per matrix) for the distance matrix
and reserve traceback for inspection and tests.
Deduplication. Popular openings appear many times with identical sequences. Aligning
each distinct sequence once reduces N² to U² pairs.
Precomputed scores. The substitution table turns move comparison into an array
lookup inside the inner loop.
Symmetry. Only the upper triangle of the distance matrix is computed.
Faster inner loop. If timing is still a problem, the inner loop can be compiled with
Numba, which typically gives large speedups for simple numeric loops.
Banded alignment (optional). Opening alignments usually stay near the diagonal, so
restricting the DP to a band of width w around it reduces each alignment to O(L · w).
This is an approximation and would be validated against the full DP on the dev set
before use.
Measure first. Runtime will be timed on the prototype and on samples of 50, 100, and
200 games to extrapolate before the full run

5. Validation and Testing Plan

 Hand-Crafted Examples
Expected scores below use the default chess scheme with gap_open = −3, gap_extend =
−1, and were worked out by hand from the recurrences.

Substitution scores are also checked directly. W:Nf3 vs. W:Nxf3 should score +1 (same
piece and square). W:Nf3 vs. W:Nc3 should score 0 (same piece). W:e4 vs. B:e4 should
score −2 (different colors). Malformed tokens such as "e4", "X:e4", and "W:" should
raise InvalidToken.
The prototype dataset is a hand-built set of 15–20 games from well-known openings:
several Sicilian Defense lines (ECO B), Ruy Lopez and Italian Game lines (C), Queen's
Gambit lines (D), King's Indian lines (E), and English Opening lines (A). On this set, each
game's nearest neighbor should come from the same opening, and leave-one-out accuracy
should be close to 100%

Synthetic ground truth. A generator will create 50 random "parent" openings and, for
each, several mutated copies with known edits: inserted or deleted blocks of 1–4 moves
(sidelines), single-move substitutions, and swapped adjacent move pairs (simple
transpositions). Each mutated copy should be nearest to its own parent. This tests
correctness and runtime at a scale where the right answer is known. It should also show the
affine-gap version outperforming linear gaps specifically on block insertions.
Real data. A stratified sample of 300–500 Lichess games (equal counts per ECO volume)
will be used for the main experiment, timing, and tuning

On hand examples, scores should exactly match the table above. On the prototype, nearest
neighbors should share an opening. On synthetic data, parents should be recovered for
nearly all copies with block edits, with lower recovery for transpositions. On real data, all
alignment configurations should beat the prefix baseline, the chess-aware scheme should
beat the simple scheme, and affine gaps should beat linear gaps, though by a smaller
margin

The following would indicate a bug rather than a real result:
A self-distance that isn't 0, or a self-score that isn't 2 × length
score(A, B) ≠ score(B, A) , since all scores are symmetric
A score above 2 × min(n, m) , which is impossible since only aligned pairs score
positively and at most +2 each
A score below the all-gaps alignment, [gap_open + (n−1)·gap_extend] + [gap_open +
(m−1)·gap_extend] , which is always a valid alignment
A traceback alignment whose column-by-column rescoring doesn't equal the DP score
Any token that appears in the traceback output a different number of times than in the
input
Classification accuracy near 20% (chance for five balanced classes) or far below the
prefix baseline


Pitfalls Carried Over from Part 1
Imbalanced and noisy openings (still relevant). ECO volumes B and C, which begin with
1. e4, are far more common than A. Design response: stratified_sample draws equal
counts per volume and warns when a volume is short, and MIN_RATING filters out low-rated
games that leave known lines early. Per-volume recall is reported so a strong overall number
can't hide a weak class.
Runtime (still relevant, now quantified). Section 4 estimates the cost. Gotoh is about
three times the per-cell work of Needleman-Wunsch, but switching from tree-building to
nearest-neighbor classification removed the tree algorithms' cost. Design response: score
only rows, deduplication, precomputed scores, symmetry, and staged timing runs, with
Numba or banding held in reserve.
Partially circular ground truth (still relevant). Lichess assigns ECO codes by matching
move sequences. Design response: the prefix baseline measures how much accuracy
comes from shared opening moves alone, and the synthetic dataset provides ground truth
that doesn't depend on ECO at all.
Tree-specific pitfalls (no longer relevant). Risks tied to UPGMA and neighbor-joining,
such as negative branch lengths and interpreting tree topology, were dropped with the
switch to nearest-neighbor evaluation.


Appendix: Generative AI Usage
Tool and version. Claude Opus 5.5 (Anthropic), accessed through claude.ai, October 2026.
Prompts. 
Provided Claude with inital version of proposal and needed to change from something that was not 
gone over in class, The AI suggested
replacing Needleman-Wunsch with Gotoh's affine-gap alignment, replacing tree-building
with nearest-neighbor classification
After drafting and outlining ideas it was given to claude to standardize and expand upon, 
the final drafted the pseudocode, complexity analysis, test
plan, and pitfall log. The author reviewed and revised the design and will verify the
hand examples independently.
Why it was used. To ensure that I was covering all of my potential pitfalls
and situations to not get stuck in loops and to get feedback on whether the project fit
the course's algorithm requirements, and to help structure a detailed pseudocode
document that a classmate could implement from. 
