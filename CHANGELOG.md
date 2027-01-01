# Changes

## 0.8.0
From what went wrong in the first three calls with these rules:
- If you say you have a doubt but not which one, it asks and waits.
- It leaves the exercise you are working on where it is, and opens the new thing on another page.
- It starts each turn with what is on the board, because the voice can be one message behind.
- If you tried an exercise, it prepares a drawing of your mistake next to the right step, and leaves the rest for you to finish.
- If the voice called something right or wrong by mistake, the next message says which one holds.

Also:
- The README names more projects like this one.
- Two studies in [docs/research.md](docs/research.md) are described better.

## 0.7.1
- A file that is not in UTF-8 is named in the message, which says what to do.
- The warning about too many rows says that a long line takes two or more.
- Each example has its own page, and the decisions behind the project are in [docs/DECISIONES.md](docs/DECISIONES.md).

## 0.7.0
**New**
- "Show me the demo" checks Python, says if it is missing and prepares an example. No notes needed.
- "Line 3" also marks that part of the drawing, and the lines keep their numbers.
- If you have met the idea, it offers a try at the key step, with your notes hidden. You can say no.

**Fixed in your notes**
- A formula closed with `$$.`, or opened with `$$` at the end of a sentence, swallowed the rest of the notes.
- The text after `\]` disappeared, and `\[...\]` in the middle of a line or `$$` in a list was not drawn.
- `a<b and c>d` was read as HTML and lost part of the sentence.
- `|x|` inside a formula broke the row of a table.
- Bold in the title of a callout, and links with a title, came out wrong.

**Fixed on the board**
- The styles of a drawing recoloured and moved the numbered lines below it.
- Long lines with `%` or arrows were cut at the edge, and Chinese text did not wrap.
- `V_1` and `\,` inside a formula were shown as they are, with no warning. Now it warns.
- Empty sheets and sheets with more than 99 lines are refused, with a message.

**Fixed elsewhere**
- The instructions mixed the steps of a chat with those of a voice call.
- The commands in the instructions failed if the plugin was in a folder with spaces.
- `--serve` could leave a request unanswered on Windows while the page changed, and failed with a port that does not exist.
- The note of a call stopped at a broken emoji.
- SECURITY.md promised more than the page does about images in other folders and about animations.
- The install steps did not include `/reload-plugins`, and one command in the examples failed.

## 0.6.1
- Repository in order: one folder per example, and a shorter README.

## 0.6.0
- Not only for studying: a day, a purchase, a room.
- It warns when a board with a drawing has too much text, and doesn't repeat line numbers.

## 0.5.0
- Drawings above the numbered lines (`--drawing`).
- Examples of thermodynamics, circuits and linear algebra.

## 0.4.0
- If you come with a doubt, Claude looks for it in your notes first.

## 0.3.0
- Notes and drawings from other people can't run code or contact anyone. See [SECURITY.md](SECURITY.md).

## 0.2.0
- The notes next to the board. New name: it was `voice-tutor`.

## 0.1.0
- The first board.
