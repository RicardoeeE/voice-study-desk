# voice-study-desk

- The skill is `skills/voice-study-desk/`: `SKILL.md`, three scripts and the page. Standard library only, Python 3.9+, no network code. `katex/` is third-party (MIT).
- After any change: `python -m unittest discover tests`. If the page changes, run `python docs/video/render.py stills` and then `video`.
- Everything here is public: no personal data, no local paths, no course material. Examples are made up.
- Claims in the README need a source or must say they are not measured.
- Bump `version` in `.claude-plugin/plugin.json` when the skill changes.
