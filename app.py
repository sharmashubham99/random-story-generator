"""Optional web UI. The core generator itself has no dependencies.

    pip install streamlit && streamlit run app.py
"""

import random

import streamlit as st

from story_generator import StoryGenerator

st.set_page_config(page_title="Random Story Generator", page_icon="📖")
st.title("Random Story Generator")
st.caption("Type a few keywords, pick a genre, get a short story. Same seed, same story.")

gen = StoryGenerator()
with st.form("story"):
    keywords = st.text_input("Keywords (comma separated)", "lighthouse, storm, an old song")
    c1, c2 = st.columns(2)
    genre = c1.selectbox("Genre", ["random"] + gen.genres)
    hero = c2.text_input("Hero name (optional)")
    seed = st.number_input("Seed", min_value=0, value=random.randint(0, 99_999), step=1)
    go = st.form_submit_button("Tell me a story", type="primary")

if go:
    story = gen.generate(keywords, None if genre == "random" else genre, int(seed), hero or None)
    st.header(story.title)
    st.caption(f"{story.genre.title()} · seed {story.seed}")
    for para in story.paragraphs:
        st.write(para)
    st.download_button("Download as Markdown", story.to_markdown(), file_name="story.md")
