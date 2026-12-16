"""
Build data/sample_openings.pgn from the Lichess chess-openings table.

The table (https://github.com/lichess-org/chess-openings, CC0) lists named
openings with their ECO code and defining move sequence. This script keeps
lines with at least MIN_PLIES half-moves, samples PER_VOLUME lines from each
ECO volume (A-E) with a fixed seed, and writes them as PGN games so the same
loader works for the sample and for real Lichess game files.

Usage:
    git clone --depth 1 https://github.com/lichess-org/chess-openings
    python scripts/build_sample_data.py chess-openings data/sample_openings.pgn
    python scripts/build_sample_data.py chess-openings data/all_openings.pgn --per-volume 0
"""

import argparse
import csv
import io
import random
from pathlib import Path

import chess.pgn


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("table_dir", help="folder containing a.tsv ... e.tsv")
    parser.add_argument("out_pgn", help="output PGN path")
    parser.add_argument("--per-volume", type=int, default=40,
                        help="lines to sample per ECO volume (0 = keep all)")
    parser.add_argument("--min-plies", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    out = []
    for volume in "abcde":
        rows = []
        with open(Path(args.table_dir) / f"{volume}.tsv", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                game = chess.pgn.read_game(io.StringIO(row["pgn"]))
                if len(list(game.mainline_moves())) >= args.min_plies:
                    rows.append((row, game))
        if args.per_volume and len(rows) > args.per_volume:
            rows = rng.sample(rows, args.per_volume)
        for number, (row, game) in enumerate(rows, start=1):
            game.headers["Event"] = "Opening reference line"
            game.headers["Site"] = f"chess-openings/{volume}.tsv#{number}"
            game.headers["ECO"] = row["eco"]
            game.headers["Opening"] = row["name"]
            game.headers["Result"] = "*"
            out.append(str(game))
        print(f"volume {volume.upper()}: {len(rows)} lines")

    Path(args.out_pgn).write_text("\n\n".join(out) + "\n")
    print(f"wrote {len(out)} games to {args.out_pgn}")


if __name__ == "__main__":
    main()
