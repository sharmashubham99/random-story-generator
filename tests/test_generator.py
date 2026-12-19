import json

import pytest

from story_generator import StoryGenerator
from story_generator.__main__ import main
from story_generator.generator import BEATS, BANK_PATH


@pytest.fixture(scope="module")
def gen():
    return StoryGenerator()


def test_same_seed_same_story(gen):
    assert gen.generate("robot", "sci-fi", seed=42).text == gen.generate("robot", "sci-fi", seed=42).text


def test_different_seeds_differ(gen):
    stories = {gen.generate("robot", "sci-fi", seed=s).text for s in range(20)}
    assert len(stories) > 15


def test_story_has_six_beats_and_no_unfilled_slots(gen):
    for seed in range(200):
        story = gen.generate("dragon, courage", seed=seed)
        assert len(story.paragraphs) == len(BEATS)
        assert "{" not in story.text and "}" not in story.text
        assert "{" not in story.title


def test_every_keyword_appears(gen):
    for seed in range(30):
        text = gen.generate("lantern, rain, old song", seed=seed).text.lower()
        assert all(k in text for k in ("lantern", "rain", "old song"))


def test_custom_hero(gen):
    story = gen.generate("tea", "mystery", seed=1, hero="Shubham")
    assert "Shubham" in story.text
    assert story.cast["hero_name"] == "Shubham"


def test_keywords_parsing_handles_list_and_blanks(gen):
    story = gen.generate(["  Moon ", "", "tide"], seed=3)
    assert "moon" in story.text.lower() and "tide" in story.text.lower()


def test_unknown_genre_raises(gen):
    with pytest.raises(ValueError, match="unknown genre"):
        gen.generate("x", "romance")


def test_bank_validation(tmp_path):
    bank = json.loads(BANK_PATH.read_text())
    del bank["templates"]["climax"]
    bad = tmp_path / "bank.json"
    bad.write_text(json.dumps(bank))
    with pytest.raises(ValueError, match="climax"):
        StoryGenerator(bad)


def test_cli_writes_markdown(tmp_path, capsys):
    out = tmp_path / "s.md"
    assert main(["-k", "compass", "-g", "fantasy", "-s", "7", "-n", "2", "-o", str(out)]) == 0
    md = out.read_text()
    assert md.count("# ") == 2 and "Fantasy story" in md


def test_cli_bad_genre_exit_code(capsys):
    assert main(["-g", "western", "-s", "1"]) == 2
