# Random Story Generator

A Python program that writes a short story from a few keywords. Characters, settings and plot devices are drawn at random from a genre bank, stitched into a six-beat story structure, and your keywords are worked into the climax and the title. Run it twice and you get two different stories. Give it a seed and you get the same one back.

I built this in my first year of B.Tech (Nov–Dec 2020) to practise Python's `random` module, string templating and simple program structure. This version is a clean rewrite with tests, a CLI and an optional web UI.

## Example

```
$ python -m story_generator -k "lighthouse, storm, an old song" -g fantasy -s 21

The Lockless Key
================

Bram, a blacksmith who hears metal sing, had spent years in a village that only appears when it snows waiting for something to happen.

Everything changed the day Bram found a key with no lock anywhere in the world.

The trouble was that a storm with a mind of its own had been planning for this moment far longer than Bram had been alive.

Alone, Bram would have failed. With a cartographer who never leaves her tower, there was at least a chance. Along the way, storm and an old song mattered more than anyone expected.

The final confrontation came at dawn, and it was lighthouse, which nobody else had taken seriously that decided it.

A storm with a mind of its own was gone, the snow village was quiet again, and Bram finally slept.
```

## How it works

- **Six beats** in a fixed order: introduction, inciting incident, conflict, ally, climax, resolution. Each beat has several sentence templates in `story_generator/data/story_bank.json`.
- **Three genres** (fantasy, sci-fi, mystery), each with its own heroes, settings, objects, villains and allies. Settings and objects have a full description for first mention and a short form for later references, so sentences don't repeat the long version.
- **Keyword weaving**: one keyword drives the climax and can become the title. Any extra keywords get a sentence of their own, so everything you type shows up in the story.
- **Reproducible**: everything goes through one `random.Random(seed)` instance.
- **Extensible**: add a genre or a template by editing the JSON. The generator checks the story bank when it loads and tells you exactly what is missing.
- **No dependencies** for the core package. Streamlit is only needed for the optional web UI.

## Run it

```bash
git clone https://github.com/sharmashubham99/random-story-generator.git
cd random-story-generator

python -m story_generator                                  # interactive mode
python -m story_generator -k "robot, friendship" -g sci-fi
python -m story_generator --hero "Your Name" -k coffee -s 7
python -m story_generator -n 3 -o stories.md               # three stories, saved as Markdown
python -m story_generator --list-genres

pip install streamlit && streamlit run app.py             # web UI
pip install pytest && pytest                              # 10 tests
```

## Layout

```
story_generator/
    generator.py           Story + StoryGenerator
    __main__.py            CLI (argparse + interactive mode)
    data/story_bank.json   genres, templates, titles
app.py                     Streamlit UI
tests/                     pytest suite
```

## Licence

MIT
