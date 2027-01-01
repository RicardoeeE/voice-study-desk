# Known limits

- **It is early.** There is one user so far, and nothing has been measured.
- **Nothing forces the voice to follow the script.** It allows 45 words per turn; in the first call I measured with these rules, half the turns were longer than 51.
- **The board** writes exponents, not stacked fractions or matrices. For those, Claude draws an SVG. The notes do show full formulas.
- **Notes:** common Markdown, `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, Obsidian callouts, and images in the same folder or near it. No footnotes, no images from the web and no links between notes.
- **A price such as `$5`** in the notes can be taken for a formula: write `\$5`.
- **The note after a call** reads a transcript format that is not documented, so an update could break it.
- **When you try a step first,** your notes are hidden, not locked: one click on *Notes* shows them, and they are in the source of the page.
- **A drawing with a web address in its styles** is refused, even inside a comment. Delete the comment and it works.
- **Two pictures are not exact:** in the sofa example the gap is drawn about 6 cm short of its 1.25 m, and the video shows the older "line 3", without the mark on the drawing.
- **Cloud sessions** don't work: the page is a file on your computer.
