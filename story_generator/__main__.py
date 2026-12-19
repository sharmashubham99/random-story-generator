"""Command-line interface.

    python -m story_generator                         # interactive
    python -m story_generator -k "dragon, friendship" -g fantasy
    python -m story_generator -k robot --seed 42 -o story.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .generator import StoryGenerator


def interactive(gen: StoryGenerator) -> None:
    print("Random Story Generator. Press Enter to accept defaults, Ctrl+C to quit.\n")
    while True:
        kws = input("Keywords (comma separated): ").strip()
        genre = input(f"Genre [{'/'.join(gen.genres)}/random]: ").strip().lower() or None
        if genre == "random":
            genre = None
        hero = input("Hero name (optional): ").strip() or None
        try:
            print("\n" + str(gen.generate(kws, genre, hero=hero)) + "\n")
        except ValueError as e:
            print(f"! {e}\n")
            continue
        if input("Another one? [Y/n] ").strip().lower() == "n":
            break


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="story_generator", description="Generate a short story from keywords.")
    p.add_argument("-k", "--keywords", help="comma separated keywords to weave into the story")
    p.add_argument("-g", "--genre", help="fantasy, sci-fi or mystery (random if omitted)")
    p.add_argument("--hero", help="name your own hero")
    p.add_argument("-s", "--seed", type=int, help="seed for a reproducible story")
    p.add_argument("-n", "--count", type=int, default=1, help="how many stories")
    p.add_argument("-o", "--output", type=Path, help="save as Markdown")
    p.add_argument("--list-genres", action="store_true")
    a = p.parse_args(argv)

    gen = StoryGenerator()
    if a.list_genres:
        print("\n".join(gen.genres))
        return 0
    if not any([a.keywords, a.genre, a.hero, a.seed is not None, a.output, a.count > 1]):
        try:
            interactive(gen)
        except (KeyboardInterrupt, EOFError):
            print()
        return 0

    try:
        stories = [gen.generate(a.keywords, a.genre, None if a.seed is None else a.seed + i, a.hero) for i in range(a.count)]
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print("\n\n".join(str(s) for s in stories))
    if a.output:
        a.output.write_text("\n---\n\n".join(s.to_markdown() for s in stories), encoding="utf-8")
        print(f"\nSaved to {a.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
