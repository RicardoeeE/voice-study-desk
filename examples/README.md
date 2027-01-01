# Examples

Everything here is made up. Each folder has:

| File | What it is |
|---|---|
| `notes.md` | The notes, as you would have them |
| `sheet.txt` | The lines of the board |
| `drawing.svg` | The drawing above them, if there is one |

To open one without Claude, from its folder:

```
python ../../skills/voice-study-desk/desk.py desk --sheet sheet.txt --drawing drawing.svg --notes notes.md
```

Then open the link it prints. On Mac and Linux it is usually `python3`; on Windows, `python` or `py`. `differential-equations` has no drawing: leave out `--drawing drawing.svg`.

- [thermodynamics](thermodynamics): work at constant temperature. `sheet_line_3.txt` is the slower board of the video. With the skill, your lines stay and their part of the drawing is marked.
- [circuits](circuits): two resistors in series.
- [linear-algebra](linear-algebra): what an eigenvector is.
- [differential-equations](differential-equations): a Bernoulli equation, without a drawing. It also has the script for a voice call, in two parts.
- [plan-a-day](plan-a-day): a to-do list turned into hours.
- [what-to-buy](what-to-buy): two fridges, and when the lines cross.
- [will-it-fit](will-it-fit): a sofa in a room.
