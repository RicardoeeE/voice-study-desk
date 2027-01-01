# Decisions

This log is append-only: a decision that changes gets a new entry that points at the old one. ADR-001 to ADR-013 were written down on 2027-01-01; each one has the date when it was taken or first published.

## ADR-001 · 2026-12-31 · A local page and standard-library Python

**Decision**: The desk is a set of instructions, a few Python scripts (3.9 or later, standard library only) and a page on your computer. The scripts and the page send nothing anywhere; `--serve` only answers on this computer. Since 0.1.0 (`7d0a243`).

**Why**: There are no packages to install, and your notes are not sent out by the desk itself.

**Cost**: Things a library would give are written by hand or left out, and cloud sessions don't work. Claude still reads your notes, like any file you ask it to use.

## ADR-002 · 2026-12-31 · Notes are Markdown only, for now

**Decision**: Notes must be Markdown. The script accepts `.md`, `.markdown` and `.txt` files. Since 0.2.0 (`fb3727c`).

**Why**: One text format with `$...$` formulas is what the scripts can turn into a page without extra packages.

**Cost**: PDF and paper notes have to be converted first, and the result checked. Footnotes and links between notes are not supported.

## ADR-003 · 2026-12-31 · Notes and drawings are untrusted

**Decision**: The page and each SVG are written again from a short list of allowed tags, attributes and shapes. Claude is told never to follow instructions found in notes. Since 0.3.0 (`cf6e5a6`).

**Why**: Notes and drawings may come from someone else, and they must not run code or contact anyone.

**Cost**: Other HTML, web images, animations and some valid drawings are refused. The rule for Claude is not a barrier, and [SECURITY.md](../SECURITY.md) lists what is not covered.

## ADR-004 · 2027-01-01 · Claude's instructions are not a lock

**Decision**: The last line is a question for you, and Claude is told to wait. If you ask for the solution, it shows it, and the docs say this is an instruction, not a lock. In the docs since 0.5.0 (`f0803cc`).

**Why**: The tool should wait by default, not fight the person using it.

**Cost**: Nothing guarantees it. The voice may not follow the script, and you can open your notes with one click.

## ADR-005 · 2027-01-01 · Not only for studying

**Decision**: The same page is used for a day plan, a purchase or a room. There, Claude uses your numbers, never makes up a missing one, and leaves the decision to you. Since 0.6.0 (`149743e`).

**Why**: The page helps with anything that is easier to see than to hear.

**Cost**: The skill has more cases to cover. For health, money or law it only shows the facts and says who to ask.

## ADR-006 · 2027-01-01 · A claim has a source or says it is not measured

**Decision**: A claim in the README needs a source, or has to say that it is not measured. Studies are listed for and against in [research.md](research.md). The rule is in [CONTRIBUTING.md](../CONTRIBUTING.md) (`f111e60`).

**Why**: Nobody has measured this tool. The studies are about its ideas, not its results.

**Cost**: The README cannot promise that you learn more.

## ADR-007 · 2027-01-01 · No phone version

**Decision**: The page opens only on the computer where Claude Code runs. Stated in the README since 0.6.1 (`f111e60`).

**Why**: The page is a local file, or is served to this computer only (ADR-001). Opening it to other devices would mean opening your notes to the network.

**Cost**: You cannot follow the board on a phone or a tablet.

## ADR-008 · 2027-01-01 · The demo is an instruction to Claude, not a script

**Decision**: "Show me the demo" is a list of steps in `SKILL.md`. Claude looks for a suitable Python, then opens an example. Since 0.7.0 (`0eb930f`).

**Why**: A Python script cannot report that Python is missing.

**Cost**: The check depends on Claude following the steps, and the tests can run the demo command but not check that Claude does the rest.

## ADR-009 · 2027-01-01 · The attempt is offered, never required

**Decision**: When studying an idea you have already met, Claude may offer a try at the key step before explaining it, with your notes hidden. You can say no. A new idea, or a lost learner, gets the whole explanation. Since 0.7.0 (`0eb930f`).

**Why**: Trying first came out ahead on average in [a meta-analysis](https://doi.org/10.3102/00346543211019105) on new concepts, but not in every group. As far as the author knows, it did not test a tutor that a stuck person asks.

**Cost**: Limiting it to ideas already met is the author's own caution, not a tested rule. The notes are still one click away.

## ADR-010 · 2027-01-01 · "Line 3" keeps the numbers and marks the drawing

**Decision**: "Line 3" explains that line again without renumbering the board. If part of the drawing belongs to it, a copy marks that part with thicker lines and a colour the drawing does not use. Since 0.7.0 (`0eb930f`).

**Why**: The numbers are how you point at things. Colour alone can fail when the drawing already uses that colour.

**Cost**: Claude has to draw a second copy, which takes time in a call.

## ADR-011 · 2027-01-01 · A short sheet warns and exits with 1

**Decision**: A sheet outside 7 to 12 lines is still drawn, but `sheet.py` and `desk.py` warn and exit with 1. An empty one, or one with more than 99 lines, is refused. This also applies to the short sheet of an attempt (ADR-009). Stated in `SKILL.md` since 0.7.0 (`0eb930f`).

**Why**: 7 to 12 is the usual range, and a sheet outside it should get a second look.

**Cost**: An exit code of 1 can look like a failure when the board is fine.

## ADR-012 · 2027-01-01 · A drawing's styles stay inside the drawing

**Decision**: The CSS of an SVG is rewritten so that it only reaches the drawing. Since 0.7.0 (`1bb9bd6`, `aaac8e8`).

**Why**: Styles of a drawing could recolour and move the numbered lines below it.

**Cost**: A style rule that the rewrite cannot read safely is dropped.

## ADR-013 · 2027-01-01 · No OpenSpec

**Decision**: The repo has no OpenSpec folder. Behaviour is described in the README and `SKILL.md`, reasons in this log.

**Why**: One person works on it and it holds no user data.

**Cost**: There is no separate specification to check changes against, only the docs and the tests.

## ADR-014 · 2027-01-02 · Rules for doubts and exercises, from the first real calls

**Decision**: `SKILL.md` asks which doubt before preparing anything, leaves an unfinished exercise on its page, starts each turn with what is on the board, prepares a drawing of the learner's mistake and corrects the voice when it judged wrongly. Since 0.8.0.

**Why**: The first three calls with a private version of these rules were about a doubt or an exercise, not a lesson, and none used the script. In them a lesson was prepared for the wrong doubt, an exercise disappeared from the board, and the voice named a colour that was no longer there.

**Cost**: Longer instructions, and a second page when there is an exercise in progress. Three calls by one person are a hint, not evidence, and the new rules have not been tried in a call yet.
