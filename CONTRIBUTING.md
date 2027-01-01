# Contributing

The most useful thing you can send is **where it lost you**: the topic, the line and what Claude said. [Open an issue](https://github.com/RicardoeeE/voice-study-desk/issues/new/choose).

For code:

- Standard library only, Python 3.9 or later, and no network code.
- `python -m unittest discover tests` must pass. Add a test for what you change.
- Examples must be made up: no course material and no personal data.
- A claim in the README needs a source, or has to say that it is not measured.

Where things are:

| Folder | What it has |
|---|---|
| `skills/voice-study-desk/` | The skill: instructions, three scripts, the page and KaTeX |
| `examples/` | One folder per example |
| `docs/` | The video, the pictures and the longer pages |
| `tests/` | All the tests |
| `tools/video/` | How the video is made. Not needed to use the skill |
