# voice-study-desk

- Where things are and the rules for code: [CONTRIBUTING.md](CONTRIBUTING.md).
- After any change: `python -m unittest discover tests`. With an f-string, remember Python 3.9: no repeated quotes inside the braces.
- Everything here is public: no personal data, no local paths, no course material.
- If the page changes, redo the video: `tools/video/voices.py`, then `render.py stills` and `render.py video`. The voices are generated, never a copy of a real person.
- When the skill changes, bump `version` in `.claude-plugin/plugin.json` and add a line to `CHANGELOG.md`.
- Before undoing something that looks odd, look in [docs/DECISIONES.md](docs/DECISIONES.md). A new decision is a new entry there; old ones are not edited.
