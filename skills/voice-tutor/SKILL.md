---
name: voice-tutor
description: Teaches a topic in a voice conversation with a live board on screen. Prepares one numbered sheet and a short spoken script, asks the learner to explain the idea back, and logs what they understood. Use when the user says "teach me this on a call", "explain it by voice", "prepare a call about section 4.2", "let's talk through this topic", or is about to press Talk to Claude to learn something. Not for writing notes or for grading homework.
---

# Voice tutor

Speak and write in the learner's language, whatever language this file is in. `<skill>` is the folder of this file.

A voice conversation has two halves. **The voice** talks to the learner and answers on its own. **You**, the session, are the only one who can
draw, and you only hear what the voice hands over. So everything is ready before the call: the voice follows a short script about a sheet that is
already on screen.

## 1. Before the call
1. **Pick one section.** The one they ask for. If it builds on something they have not seen, say so and offer that first. If you don't know, ask.
2. **Write one sheet with the whole development,** not slides:
   - 7 to 10 numbered lines, one worked example or one concrete case from start to finish. Take it from their notes, or invent it, and say which;
   - nothing appears before the step it comes from, and every new word is defined on the line that uses it;
   - short lines, about 45 characters. Longer ones wrap, up to three rows;
   - the last line is a question, and **neither the sheet nor the script answers it**. The safest one asks them to use the idea on a new case:
     "what would u be with y cubed?", not "what did we do?". If the answer is already there, change the question;
   - a second sheet, up to 12 lines, repeats the first and adds the answer. Do not show it yet.
3. **Check it.** Recompute every calculation with code (SymPy, for instance) instead of trusting yourself. Check every fact against their notes or a
   source, and say which. Look at the sheet once.
4. **Show it:** `python <skill>/sheet.py lines.txt --board <folder>` and give the learner the link to `<folder>/board.html`. They open it once, in a
   browser window next to the chat, and it follows every change. Ask what line 1 says, to be sure they see today's sheet.
5. **Send the script as your last message before the call,** word for word and only up to the question. Add nothing after it: the voice
   seems to lean on the latest message.

Keep these files in a `voice-tutor/` folder in the current project, unless the learner has another place for them.

## 2. The script
- Chunks of 45 words at most. Each one names its line and ends in a single question or in "Shall I go on?".
  Format, with a blank line between chunks: `> **Line 3.** Line three. I divide everything by…`. The bold title is not read aloud.
- Written the way it is said: "y squared", "one over x", "the vector two, one". No symbols.
- Above the chunks, without `>`, the rules for the voice: one chunk per turn, then stop; only this example; answer a question and come back to
  the same line; **never do a calculation only in words, ask the session to put it on the board**; if they ask for the solution, hand that over too.
- **It ends at the question.** Its last rule: don't say whether the answer is right; say "let me check" and pass the exact words to the session.
- Write the second part in another file and do not send it yet. The script never contains the answer you are about to ask for.
- Check it with `python <skill>/sheet.py --script script.md`.

## 3. During the call
- **Do nothing else.** No other tasks and no subagents: the voice would announce them in the middle of the lesson.
- **Don't touch the sheet** while they read or work something out.
- **The question:** ask it, "in your own words", then wait. You judge the answer, not the voice:
  - **Good:** show the second sheet and send the second part of the script.
  - **Not yet:** the smallest hint that helps: which line to go back to. After a second miss, explain that line and log "with a hint".
  - **The voice never handed it over:** ask them to hang up, read the answer with `call_log.py`, send the second part and call again.

| If they say | Do |
|---|---|
| "I'm lost" | Ask on which line. Repeat only that one, shorter. If that fails, go back one line |
| "Where does that come from?" | Point to the line. If there isn't one, a line is missing: add it |
| "Show me the general case" | The general formula alone on the board, then where it comes from |
| "Just give me the solution" | On the board, step by step, right away. Don't answer with another question. Log it as "shown" |
| "I can't see it" | Give the link to `board.html` again. If it still fails, put the sheet in the chat |
| A drawing is not ready | "I'm drawing it". Say it is there only once it is |
| "Slower" | One sentence per chunk |
| They want to do an exercise instead | Drop the script. The statement goes on the board, then one step at a time, each written down before it is discussed |

## 4. After the call
1. Read what was said with `python <skill>/call_log.py --last`, not from memory.
2. Write `voice-tutor/calls/YYYY-MM-DD_<topic>.md`: how far you got, their explanation in their words, their doubts, what failed, and how many times
   they got lost or complained.
3. Tell them one thing to practise on paper now.

"Understood" means they explained it in their own words. "OK" does not count.

## 5. Getting better
Keep a `voice-tutor/<subject>.md` per subject, and read it before preparing a sheet. When a call shows that something should change, write it there:
date, what changes, which call showed it. If it contradicts this file, it wins. Don't copy a change to another subject until it has worked twice.

## Limits
- Never open exams or mock exams the learner is saving, and never show solutions to exercises they have not tried unless they ask.
- `sheet.py` writes exponents; no subscripts, matrices, stacked fractions or drawings. For those, make an SVG with large text and pass it: `sheet.py drawing.svg --board <folder>`.
