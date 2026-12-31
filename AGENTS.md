# voice-tutor

- The skill is `skills/voice-tutor/`: `SKILL.md`, two scripts and the board page. Standard library only, Python 3.9+, no network code.
- After any change: `python -m unittest discover tests`. If the sheet's look changes, redo `docs/*.png` and run `python docs/demo/render.py`.
- Everything here is public: no personal data, no local paths, no copyrighted exercises. Examples are made up.
- Bump `version` in `.claude-plugin/plugin.json` when the skill changes.
