"""Template-based random story generator.

A story is assembled from six beats (introduction, inciting incident, conflict, ally,
climax, resolution). Each beat has several templates; characters, settings and objects
are drawn at random from a genre bank. User keywords are woven into the climax and title,
so the same keywords give a story that feels tailored but is different every run.
Pass a seed to make a story reproducible.
"""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass, field
from pathlib import Path

BANK_PATH = Path(__file__).parent / "data" / "story_bank.json"
BEATS = ("introduction", "inciting", "conflict", "ally", "climax", "resolution")


@dataclass
class Story:
    title: str
    genre: str
    paragraphs: list[str]
    seed: int | None = None
    cast: dict[str, str] = field(default_factory=dict)

    @property
    def text(self) -> str:
        return "\n\n".join(self.paragraphs)

    def to_markdown(self) -> str:
        return f"# {self.title}\n\n*{self.genre.title()} story*\n\n{self.text}\n"

    def __str__(self) -> str:
        line = "=" * len(self.title)
        return f"{self.title}\n{line}\n\n{self.text}"


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _first_name(hero: str) -> str:
    """'Aria, a stubborn apprentice mage' -> 'Aria'; 'Dr. Mira Osei, ...' -> 'Dr. Mira Osei'."""
    return hero.split(",")[0].strip()


def _clean_keywords(keywords) -> list[str]:
    if isinstance(keywords, str):
        keywords = re.split(r"[,;]", keywords)
    return [k.strip().lower() for k in (keywords or []) if k and k.strip()]


class StoryGenerator:
    def __init__(self, bank_path: str | Path = BANK_PATH):
        self.bank = json.loads(Path(bank_path).read_text(encoding="utf-8"))
        self._validate()

    def _validate(self) -> None:
        for beat in BEATS:
            if not self.bank["templates"].get(beat):
                raise ValueError(f"story bank has no templates for beat {beat!r}")
        for name, g in self.bank["genres"].items():
            for key in ("heroes", "settings", "objects", "villains", "allies"):
                if not g.get(key):
                    raise ValueError(f"genre {name!r} is missing {key!r}")
            for key in ("settings", "objects"):
                if any(not {"full", "short"} <= set(item) for item in g[key]):
                    raise ValueError(f"every entry in {name!r}.{key} needs 'full' and 'short'")

    @property
    def genres(self) -> list[str]:
        return sorted(self.bank["genres"])

    def generate(
        self,
        keywords: list[str] | str | None = None,
        genre: str | None = None,
        seed: int | None = None,
        hero: str | None = None,
    ) -> Story:
        rng = random.Random(seed)
        genre = genre.lower() if genre else rng.choice(self.genres)
        if genre not in self.bank["genres"]:
            raise ValueError(f"unknown genre {genre!r}; choose from {', '.join(self.genres)}")
        pool = self.bank["genres"][genre]

        kws = _clean_keywords(keywords) or [rng.choice(self.bank["default_keywords"])]
        hero_full = hero.strip() if hero and hero.strip() else rng.choice(pool["heroes"])
        cast = {
            "hero": hero_full,
            "hero_name": _first_name(hero_full),
            "setting": (setting := rng.choice(pool["settings"]))["full"],
            "object": (obj := rng.choice(pool["objects"]))["full"],
            "villain": rng.choice(pool["villains"]),
            "ally": rng.choice(pool["allies"]),
        }
        kw = rng.choice(kws)
        slots = {
            **cast,
            "hero_cap": _cap(cast["hero"]),
            # "Aria, a young mage" needs a closing comma when it is the subject of a sentence.
            "hero_subject": _cap(cast["hero"]) + ("," if "," in cast["hero"] else ""),
            "ally_cap": _cap(cast["ally"]),
            "villain_cap": _cap(cast["villain"]),
            "setting_short": setting["short"],
            "setting_short_title": _cap(re.sub(r"^the ", "", setting["short"])).title(),
            "object_short": obj["short"],
            "kw": kw,
            "kw_title": kw.title(),
        }
        slots["keyword_phrase"] = rng.choice(self.bank["keyword_phrases"]).format(**slots)

        paragraphs = [rng.choice(self.bank["templates"][beat]).format(**slots) for beat in BEATS]
        # Extra keywords each get a sentence so every word the user typed shows up.
        extra = [k for k in kws if k != kw]
        if extra:
            joined = extra[0] if len(extra) == 1 else ", ".join(extra[:-1]) + f" and {extra[-1]}"
            paragraphs[3] += f" Along the way, {joined} mattered more than anyone expected."
        title = rng.choice(self.bank["titles"]).format(**slots)
        return Story(title=title, genre=genre, paragraphs=[_cap(p) for p in paragraphs], seed=seed, cast=cast)
