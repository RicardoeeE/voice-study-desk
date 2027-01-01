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

Then open the link it prints. If `python` is not found, use `python3`.

- [thermodynamics](thermodynamics): work at constant temperature. Run it again with `--sheet sheet_line_3.txt` to see how a line is explained.
- [circuits](circuits): two resistors in series.
- [linear-algebra](linear-algebra): what an eigenvector is.
- [differential-equations](differential-equations): a Bernoulli equation, without a drawing. It also has the script for a voice call, in two parts.
- [plan-a-day](plan-a-day): a to-do list turned into hours.
- [what-to-buy](what-to-buy): two fridges, and when the lines cross.
- [will-it-fit](will-it-fit): a sofa in a room.
