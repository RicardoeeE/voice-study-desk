# Security

Notes and drawings may come from someone else, so the page treats them as untrusted.

| What | How |
|---|---|
| Notes cannot run code | The page is written again from a short list of tags and attributes. If something got past that, the page only runs scripts that carry its own random key |
| Opening notes contacts nobody | Images are only read from paths that start at the notes, never from an address or another computer. With `..` they can be in any folder of the same disk; they are only shown to you. A web link in the notes is only followed if you click it |
| Drawings are only drawings | An SVG is written again from its shapes and texts. One with scripts, animation elements or outside references is rejected |
| Formulas are only formulas | Macro definitions and trusted commands of KaTeX are off |
| `--serve` is private | Only this computer, at a random address, only the files of the desk, and no other web page can read them |
| Notes are not orders | The skill tells Claude never to follow instructions found in them. That is a rule for a model, not a barrier: read notes from strangers before you use them |

Not covered: a program already running with your user, or a project folder that someone else controls.

No software is free of holes. If you find one, [open an issue](https://github.com/RicardoeeE/voice-study-desk/issues) saying which part is affected, without the details, and I will give you a private way to send them.
