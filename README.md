# voice-study-desk

**A whiteboard for Claude Code: it explains your doubt step by step next to your own notes, then asks you.**

**English** · [Español](README.es.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE) ![Python packages: none](https://img.shields.io/badge/python_packages-none-2ea44f) ![Status: early](https://img.shields.io/badge/status-early-orange)

<img src="docs/desk.gif" alt="A question about work in thermodynamics. The board fills with a p-V diagram and numbered steps, next to the notes. The learner gets lost on line 3, and the board explains that line. Then a circuit, eigenvectors and a differential equation" width="860">

<sub>The real page, with the made-up examples in this repo. <a href="docs/desk.mp4"><b>Watch it with sound</b></a>. Both voices are AI-generated and follow a script: it is not a recorded call.</sub>

A chat answers a doubt with a wall of text. [A voice call](https://claude.com/changelog/voice-conversations-in-claude-code) reads you formulas you can't see. With this skill you ask, and Claude looks in
the notes of your project, puts the steps on a board and opens your notes beside them. When you get lost you say "line 3", and it explains line 3.

It works in the chat or in a voice call. The skill is free; you need [Claude Code](https://code.claude.com).

## What you get

- **A board:** the steps in numbered lines, with a drawing above when it helps: a p-V diagram, a circuit, vectors.
- **Your notes next to it:** a Markdown file with formulas, tables and images, opened at the section you ask for.
- **A page that Claude can change during the call:** a new sheet, or a jump to another section. One button hides the notes when it asks you something.
- **A question at the end, for you.** Claude is told to wait for your answer. If you ask for the solution, it shows it: this is an instruction, not a lock.
- **Rules for the voice:** short chunks, and no sums out loud: they go on the board.
- **A note after the call,** written by Claude from the transcript: how far you got, your explanation and your doubts.

## How to start

You need the Code tab of [Claude Desktop](https://claude.com/download) and Python 3.9 or later. There is nothing else to download: the skill is a set of instructions for Claude and the page it uses.

1. **Open** in Claude Code the folder with your notes. They must be Markdown files (`.md`). If yours are in PDF or Word, ask Claude to turn one chapter into Markdown first, and check it.
2. **Paste** these two lines, one at a time:

   ```
   /plugin marketplace add RicardoeeE/voice-study-desk
   /plugin install voice-study-desk@voice-study-desk
   ```

3. **Ask** your doubt as you would say it: *I don't get why the work at constant temperature has a logarithm. Put it on the board.*
4. **Open** the link Claude gives you, next to the chat or on a second screen. It changes by itself from then on.
5. When you get lost, **say the line:** *I'm lost on line 3.*

**To do it talking,** like in the video: ask for a call about your doubt, and press **Talk to Claude** when the page is ready. Voice calls are in beta and need a paid plan. Use a local session, not a cloud one.

**Which model and effort?** I gave the same doubt and notes to four set-ups, once each, so take it as a hint:

| Model | What came out | Time |
|---|---|---|
| Haiku | Right, but it only rewrote the notes, with no drawing | 54 s |
| **Sonnet, low effort** | A drawing and a good explanation, easy to read | 80 s |
| Sonnet, medium effort | Much the same | 90 s |
| Opus, medium effort | The deepest explanation, with too much text on the board | 121 s |

I would start with Sonnet and low or medium effort, and move to Opus when something won't go in.

## Not only for studying

The notes can be any Markdown file: a to-do list, prices, the measurements of a room.

| Ask | The board |
|---|---|
| [Plan my day](example/plan-a-day) | Your hours as bars, with the fixed things first |
| [Which fridge should I buy?](example/what-to-buy) | What each one costs over the years, and where the lines cross |
| [Will this sofa fit?](example/will-it-fit) | The room to scale, and the space left to walk past |
| [Thermodynamics](example/thermodynamics), [circuits](example/circuits), [linear algebra](example/linear-algebra), [differential equations](example) | The drawing and the steps |

To see one without Claude:

```
git clone https://github.com/RicardoeeE/voice-study-desk
cd voice-study-desk/example/what-to-buy
python ../../skills/voice-study-desk/desk.py desk --sheet sheet.txt --drawing drawing.svg --notes notes.md
```

If `python` is not found, use `python3`. To see the page inside the Claude app, ask Claude to serve it and open it in the app's browser pane.

## Where it comes from

I study mechanical engineering, and this is the public version of what I use for differential equations and linear algebra. The rules come from my own calls. For example, "don't do sums out loud, put them on the
board" is there because that is where I kept getting lost.

The notes are the other half. I am refining a way to make them, always in the same shape: idea, formula, why, method and typical mistake. [The example](example/notes.md) follows it, but yours
can have any shape.

## Why not just ask Claude?

You can, and a good prompt gets you most of the teaching. What this adds is what a prompt can't: the board and your notes side by side, lines you can point at, drawings, and a page that changes while you talk.

If your notes don't cover the doubt, Claude is told to say so. It can still be wrong: check it, like any explanation.

**Similar tools.** There are others, and some do more: [learnly.sh](https://github.com/Taz33m/learnly.sh) and [teach](https://github.com/aidenwboudr/teach) are whole tutors for Claude Code, with lessons and review. This one is smaller: one doubt, your notes,
one page, no extra keys or models to install.

## What research says, for and against

Nobody has measured this tool. These studies are about its ideas, not its results:

- **Hearing it instead of reading it does not teach more.** In a [2026 randomized experiment](https://arxiv.org/abs/2609.23958) (preprint, 86 students, another tutor), voice and text led to equivalent learning, and students came to
  prefer voice. What helped was how the tutor taught.
- **A figure in front while you listen** helps a little on average, [less once publication bias is corrected](https://doi.org/10.1007/s10936-011-9180-4).
- **Short chunks with pauses** [help you remember and apply](https://doi.org/10.1007/s10648-018-9456-4), but take longer.
- **Explaining it yourself** [helps in general](https://doi.org/10.1007/s10648-018-9434-x). In one review of worked examples in maths, though, [adding it reduced the benefit](https://doi.org/10.1007/s10648-023-09745-1).
- **Getting the answers from an AI can hurt:** in [a school experiment](https://doi.org/10.1073/pnas.2422633122), students did worse once it was taken away, and much less so with a tutor designed to avoid that. That is why
  the question at the end is yours to answer.

## What it does not do

- **It is early, and I have not measured whether you learn more or faster.** There is one user: me.
- Nothing forces the voice to follow the script. The script allows 45 words per turn; in the first call I measured with these rules, half the turns were longer than 51.
- The board writes exponents, not stacked fractions or matrices. For those, Claude draws an SVG. The notes show full formulas.
- Notes: common Markdown, `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, Obsidian callouts and images in the same folder or near it. No footnotes, no images from the web and no links between notes.
- The log reads a transcript format that is not documented, so an update could break it.

## Privacy

Claude reads the notes you ask it to use, as with any file. Apart from that, the scripts send nothing anywhere and the page loads nothing from the internet. The log reads the transcripts that Claude Code keeps in `~/.claude/projects` and shows them in your session. Your notes and logs stay in
your project: check them before you push it anywhere. Notes made by someone else are treated as untrusted: see [SECURITY.md](SECURITY.md).

## Help

Did it lose you? [Open an issue](https://github.com/RicardoeeE/voice-study-desk/issues) with the topic, the line and what the voice said.

Tests: `python -m unittest discover tests`. MIT license; formulas by [KaTeX](https://katex.org) (MIT). Not affiliated with Anthropic.
