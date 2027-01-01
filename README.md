<div align="center">

# Voice Study Desk

**A whiteboard for Claude Code.**<br>
It explains your doubt step by step next to your own notes, then asks you.

[![Tests](https://github.com/RicardoeeE/voice-study-desk/actions/workflows/tests.yml/badge.svg)](https://github.com/RicardoeeE/voice-study-desk/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/RicardoeeE/voice-study-desk)](https://github.com/RicardoeeE/voice-study-desk/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**English** · [Español](README.es.md)

<img src="docs/desk.gif" alt="A question about work in thermodynamics. The board fills with a p-V diagram and numbered steps, next to the notes. The learner gets lost on line 3, and the board explains that line. Then a circuit, eigenvectors, a day plan, two fridges and a sofa" width="860">

<sub><a href="docs/desk.mp4"><b>Watch it with sound</b></a> · The real page with made-up examples. Both voices are AI-generated and scripted: it is not a recorded call.</sub>

</div>

A chat answers a doubt with a wall of text, and a voice call reads you formulas you can't see. With this skill, Claude looks for the doubt in the notes of your project, puts the steps on a board and opens your notes beside it.
When you get lost you say *line 3*, and it explains line 3.

## Start in three steps

You need [Claude Code](https://claude.com/download) on a computer and [Python](https://www.python.org/downloads/) 3.9 or later. Your own notes, in Markdown (`.md`), can wait until you have seen the demo.

**1. Open** the folder with your notes in Claude Code. For the demo, any folder will do.

**2. Paste** these lines, one at a time:

```
/plugin marketplace add RicardoeeE/voice-study-desk
/plugin install voice-study-desk@voice-study-desk
/reload-plugins
```

If `/plugin` does not work there, use a terminal: the first two lines with `claude plugin` instead of `/plugin`. Then open a new session.

**3. Say** *show me the demo*. Claude checks Python, tells you if it is missing and prepares an example with made-up notes. If it asks to run Python or `desk.py`, allow it. Then open the link, or paste it into your browser.

After that, ask about your notes, as you would say it:

> I don't get why the work at constant temperature has a logarithm. Put it on the board.

The page changes by itself from then on. To do it **talking**, ask for a call about your doubt and press **Talk to Claude** (beta, on paid plans).

## What you can ask

| | |
|---|---|
| <img src="docs/img/thermodynamics.png" alt="A p-V diagram and its steps, next to the notes" width="400"><br>**Theory and problems**<br>[Thermodynamics](examples/thermodynamics) · [circuits](examples/circuits) · [linear algebra](examples/linear-algebra) · [differential equations](examples/differential-equations) | <img src="docs/img/what-to-buy.png" alt="What two fridges cost over ten years" width="400"><br>**What to buy**<br>[Two fridges](examples/what-to-buy), and the year when the cheap one stops being cheap |
| <img src="docs/img/plan-a-day.png" alt="A day as coloured bars, next to a to-do list" width="400"><br>**A plan for the day**<br>[Your to-do list](examples/plan-a-day) as hours, with what doesn't fit | <img src="docs/img/will-it-fit.png" alt="A room to scale with a sofa" width="400"><br>**Will it fit?**<br>[The room to scale](examples/will-it-fit) and the space left to walk past |

Every example is made up, and you can [open them without Claude](examples/README.md).

## How it works

- **The board** has numbered lines, with a drawing above when the thing has a shape.
- **Your notes** open at the right section: formulas, tables and images included.
- **The last line is for you.** Claude is told to wait for your answer. If you ask for the solution, it shows it: an instruction, not a lock.
- **In a call,** the voice is told to speak in short chunks and to leave the sums to the board. It [doesn't always](docs/limits.md).

It is a [set of instructions](skills/voice-study-desk/SKILL.md) for Claude and a local page. Nothing else to install.

## Which model

**Sonnet, with low or medium effort.** Move to Opus when something won't go in. I gave the same doubt once to each, so take it as a hint:

| Model | The board it made | Time |
|---|---|---|
| Haiku | Right, but it rewrote the notes, with no drawing | 54 s |
| **Sonnet, low effort** | Short and clear, with a drawing | 80 s |
| Sonnet, medium effort | Much the same | 90 s |
| Opus, medium effort | The deepest explanation, with too much text | 121 s |

## Questions

<details><summary><b>Why not just ask Claude?</b></summary>

You can, and a good prompt gets you most of the explanation. What this adds is the board next to your notes, lines you can point at, drawings, and a page that changes while you talk.
</details>

<details><summary><b>Does it help you learn?</b></summary>

I don't know: I have not measured it, and there is one user so far, me. [What research says about its ideas](docs/research.md), for and against.
</details>

<details><summary><b>Can it be wrong?</b></summary>

Yes, like any explanation. It is told to recompute the sums and to say when your notes don't cover the doubt. Check it anyway.
</details>

<details><summary><b>My notes are in PDF or on paper</b></summary>

Only Markdown works for now. Ask Claude to turn one chapter into Markdown, and check it.
</details>

<details><summary><b>Where do my notes go?</b></summary>

Claude reads them, as with any file you ask it to use. The page and the scripts send nothing anywhere. Notes made by someone else are treated as untrusted: see [SECURITY.md](SECURITY.md).
</details>

<details><summary><b>Does it work on a phone?</b></summary>

No. The page opens only on the computer where Claude Code runs.
</details>

<details><summary><b>Is there anything like it?</b></summary>

Yes, and most do more. From their own pages, without having tried them:

- [chalkroom](https://github.com/kotebibo/chalkroom), [teach](https://github.com/aidenwboudr/teach) and [learnly.sh](https://github.com/Taz33m/learnly.sh): whole tutors for Claude Code, with a board, a voice and your own material.
- [openstudy](https://github.com/delsqrdpsi/openstudy): a tutor you run yourself, with a board and a voice you can interrupt.
- [claude-whiteboard](https://github.com/heavix67/claude-whiteboard): Claude draws beside the chat, next to the page of your PDF.
- [socratic-tutor](https://github.com/jlu1023/socratic-tutor): a tutor for your own notes. Its page is also called Study Desk; the two projects are not related.

This one is small on purpose: one doubt, your notes, one page. What I have not found elsewhere is saying *line 3* in a call and having that line explained and marked, with your notes beside it.
</details>

[Known limits](docs/limits.md) · [Decisions](docs/DECISIONES.md) · [Changes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

---

I study mechanical engineering, and this is the public version of what I use. The rules come from my own calls: "no sums out loud" is there because that is where I kept getting lost. If it loses you, [tell me on which line](https://github.com/RicardoeeE/voice-study-desk/issues).

<sub>MIT license. Formulas by <a href="https://katex.org">KaTeX</a>. Not affiliated with Anthropic.</sub>
