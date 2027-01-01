"""What was said in a Claude Code voice conversation, read from the session's local transcript. Python 3.9+, no packages.

  python call_log.py --last [SESSION_ID]   last call of this session (or of the given one): length, words per turn and transcript
  python call_log.py                       one row per call, for the project in the current folder
  python call_log.py --all                 one row per call, for every project

It only reads files in ~/.claude/projects and sends nothing anywhere. The transcript format is not documented and may change.
"""
import json
import os
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

GAP = 600  # seconds of silence that separate two calls


def turns(path):
    """[(time, who, text)] of what was spoken."""
    out = []
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"voice_call_talk"' not in line:
                continue
            try:
                d = json.loads(line)
                if d.get("subtype") != "voice_call_talk":
                    continue
                t = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone()
                m = re.search(r"^(\w+) \(voice\): (.*)", d["content"], re.S | re.M)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if m:
                out.append((t, "learner" if m[1] == "User" else "voice", re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", m[2]).strip()))
    return out


def calls(said):
    out = []
    for turn in said:
        if not out or (turn[0] - out[-1][-1][0]).total_seconds() > GAP:
            out.append([])
        out[-1].append(turn)
    return out


def summary(call):
    words = [len(text.split()) for _, who, text in call if who == "voice"] or [0]
    minutes = (call[-1][0] - call[0][0]).total_seconds() / 60
    return (f"{call[0][0]:%Y-%m-%d %H:%M}  {minutes:3.0f} min  learner {sum(w == 'learner' for _, w, _ in call):>3} turns  "
            f"voice {sum(w == 'voice' for _, w, _ in call):>3} turns  words per voice turn: median {statistics.median(words):.0f}, max {max(words)}")


def main(args):
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    if args and args[0] == "--last" and len(args) <= 2:
        session = args[1] if len(args) == 2 else os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        if not re.fullmatch(r"[\w-]{6,}", session):
            print("Which session? Add its id: the name of its .jsonl file.")
            return 1
        if len({p.stem for p in config.glob(f"*/{session}*.jsonl")}) > 1:
            print("Several sessions start like that: write more of the id.")
            return 1
        found = [c for p in config.glob(f"*/{session}*.jsonl") for c in calls(turns(p))]
        if not found:
            print(f"No voice calls found in {session}.")
            return 1
        call = max(found, key=lambda c: c[0][0])
        print(summary(call) + "\n")
        for t, who, text in call:
            print(f"{t:%H:%M:%S}  {who}: {text}")
        return 0
    if args not in ([], ["--all"]):
        print(__doc__)
        return 2
    folder = "*" if args else re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd()))
    rows = [(c[0][0], p.stem[:8], c) for p in config.glob(f"{folder}/*.jsonl") for c in calls(turns(p))]
    for _, session, call in sorted(rows, key=lambda r: r[0]):
        print(session, summary(call))
    if not rows:
        print("No voice calls found here." if args else "No voice calls found for this folder. Try --all.")
    return int(not rows)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
