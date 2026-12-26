"""The lab notebook, one file per experiment.

  python research/lab.py new "Does scouting early help?"   start an entry from the template
  python research/lab.py index                             rebuild LOG.md from the entries
  python research/lab.py check                             look for things that should not be published
"""
import datetime, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
LOG = os.path.join(ROOT, "log")
VERDICTS = ("planned", "running", "passed", "failed", "mixed", "described")


def entries():
    for name in sorted(os.listdir(LOG)):
        if not re.match(r"\d{3}-.*\.md$", name):
            continue
        text = open(os.path.join(LOG, name), encoding="utf-8").read()
        head = dict(re.findall(r"^(\w+): *(.*)$", text.split("---")[1], re.M))
        if head.get("verdict") not in VERDICTS:
            sys.exit(f"{name}: verdict must be one of {', '.join(VERDICTS)}")
        yield name, head


def new(title):
    number = max([int(n[:3]) for n, _ in entries()], default=0) + 1
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower().replace("'", "")).strip("-")
    slug = slug if len(slug) <= 50 else slug[:51].rsplit("-", 1)[0]
    path = os.path.join(LOG, f"{number:03d}-{slug}.md")
    text = open(os.path.join(LOG, "TEMPLATE.md"), encoding="utf-8").read()
    text = text.replace("TITLE", title).replace("DATE", datetime.date.today().isoformat())
    open(path, "w", encoding="utf-8").write(text)
    index()
    print("Created", os.path.relpath(path, ROOT))


def index():
    rows = [
        f"| {n[:3]} | {h['date']} | [{h['title']}](log/{n}) | {h['verdict']} | {h['short']} |"
        for n, h in entries()
    ]
    text = (
        "# Experiment log\n\nBuilt by `python research/lab.py index`. Edit the files in `log/`, not this one.\n\n"
        "| No. | Date | Question | Verdict | In short |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    open(os.path.join(ROOT, "LOG.md"), "w", encoding="utf-8").write(text)
    print(len(rows), "entries in LOG.md")


def check():
    """Private words, one per line, go in .private-words, which git ignores."""
    words = os.path.join(REPO, ".private-words")
    words = [w.strip().lower() for w in open(words, encoding="utf-8") if w.strip()] if os.path.exists(words) else []
    found = []
    for folder, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv", "__pycache__")]
        for name in files:
            path = os.path.join(folder, name)
            show = os.path.relpath(path, REPO)
            if name in (".private-words", ".DS_Store"):
                continue
            if name.lower().endswith((".pgn", ".parquet", ".env")) or "do_not_open" in name.lower():
                found.append(f"{show}: this kind of file stays private")
            if os.path.getsize(path) > 5_000_000:
                found.append(f"{show}: larger than 5 MB")
            text = (show + "\n" + open(path, encoding="utf-8", errors="ignore").read()).lower()
            found += [f"{show}: contains '{w}'" for w in words if w in text]
    print("\n".join(found) or f"Nothing found ({len(words)} private words checked)")
    return 1 if found else 0


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "new" and len(sys.argv) == 3:
        new(sys.argv[2])
    elif command == "index":
        index()
    elif command == "check":
        sys.exit(check())
    else:
        sys.exit(__doc__)
