# voice-tutor

**A Claude Code skill that teaches you out loud, with a board on screen.**

**English** · [Español](README.es.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE) ![Dependencies: none](https://img.shields.io/badge/dependencies-none-2ea44f) ![Status: experimental](https://img.shields.io/badge/status-experimental-orange)

<img src="docs/demo.gif" alt="Re-enacted call: the numbered sheet on the left and the conversation on the right. Claude asks about line eight, the learner answers, and the sheet changes" width="860">

<sub>Re-enacted with the example in this repo. A real call has sound. <a href="docs/demo.mp4">Watch as MP4</a>.</sub>

Claude Code can now [hold a voice conversation](https://claude.com/changelog/voice-conversations-in-claude-code). I tried to study with it and kept getting lost: it read
formulas out loud, talked for too long, and answered its own questions. This skill is the set of rules that came out of those calls.

## What it does

1. **One sheet, not slides.** The whole development in 7 to 10 numbered lines, so you can both say "line 5".
2. **A short script for the voice.** At most 45 words at a time, then it stops.
3. **It asks you to use the idea on a new case,** in your own words. Claude is told to keep the answer off the sheet and out of the script.
4. **The board changes while you talk.** Open one page in your browser; it follows by itself.
5. **It writes down what you understood,** from the transcript and in your own words.

## Try it

You need Python 3.9 or later and the Code tab of Claude Desktop, with voice conversations: a beta that
[comes with paid plans](https://claude.com/changelog/voice-conversations-in-claude-code). Use a local session, not a cloud one, because the board is a file on your computer. In Claude Code:

```
/plugin marketplace add RicardoeeE/voice-tutor
/plugin install voice-tutor@voice-tutor
```

Or copy `skills/voice-tutor` into `~/.claude/skills/`. Then, in the project where your notes are:

> Prepare a call about Bernoulli equations

Open the link it gives you, check that you see the sheet, and press **Talk to Claude**.

## See it without calling

[`example/`](example) has a full lesson: both sheets and both halves of the script. To put it on a board:

```
python skills/voice-tutor/sheet.py example/sheet_1.txt --board board
```

Run it again with `sheet_2.txt` and the open page changes on its own. If `python` is not found, use `python3`.

## What is not proven

- **It is experimental.** The rules come from one student's calls. I have not measured whether you learn more with it.
- Nothing forces the voice to follow the script. It sometimes wanders; the skill says what to do then.
- The sheet writes exponents, not subscripts, stacked fractions or matrices. For those, Claude makes an SVG.
- `call_log.py` reads a local transcript format that is not documented, so an update could break it.

## Privacy

The scripts have no network code. `call_log.py` reads the transcripts Claude Code keeps in `~/.claude/projects`, and prints them in your session. Notes and call logs
stay in your project: check them before you push it anywhere.

## Help

Did it lose you in a call? [Open an issue](https://github.com/RicardoeeE/voice-tutor/issues) with the topic, the line where you got lost and what the voice said. That is how the rules get better.

Tests: `python -m unittest discover tests`. MIT license. Not affiliated with Anthropic.
