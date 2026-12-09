#!/usr/bin/env python3
"""Refresh the private reader copy and existing local site exports."""

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import string
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from scrivlib import Binder, ScrivError, content_digest, find_scrivx, read_text


SITE_FOLDERS = {"Manuscript", "Characters", "Story Plan", "World"}
NOVEL = Path("src/content/novel")
SCENE_HANDLE = re.compile(r"a\d+[a-z]\d+_[a-z0-9_]+")
ESCAPED_PUNCTUATION = re.compile(r"\\([" + re.escape(string.punctuation) + r"])")
SCRIVENER_ESCAPES = set("\\*#-|`.>{}")


def fingerprint(project):
    return digest(find_scrivx(project).read_bytes()), content_digest(project)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def clean_body(body):
    return "\n".join(re.sub(r"(?<! ) $", "", line) for line in body.splitlines()
                     if not line.lstrip().startswith("%%")).strip()


def reader_copy(cards):
    sections = ["Remember Rain\nManuscript in progress"]
    previous = ()
    for card, body in cards:
        if len(card.parents) < 2 or card.parents[0] != "Manuscript":
            continue
        if card.parents[1] == "Dead Ends":
            continue
        lines = body.splitlines()
        if lines and SCENE_HANDLE.fullmatch(lines[0].strip()):
            body = "\n".join(lines[1:]).strip()
        if not body:
            continue
        headings = tuple(card.parents[1:])
        for index, heading in enumerate(headings):
            if headings[:index + 1] != previous[:index + 1]:
                sections.append(heading)
        previous = headings
        title = re.sub(r"^\d+\s+", "", card.title)
        sections.append(f"{title}\n\n{body}")
    if len(sections) == 1:
        raise ScrivError("No manuscript text found for the reader copy.")
    return ("\n\n" + "─" * 36 + "\n\n").join(sections).encode("utf-8") + b"\n"


def git_paths(repo, *args):
    output = subprocess.check_output(
        ["/usr/bin/git", "-C", str(repo), *args, "--", str(NOVEL)]
    )
    return {Path(os.fsdecode(path)) for path in output.split(b"\0") if path}


def replace_file(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".remember-rain-")
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
        if path.exists():
            temp.chmod(path.stat().st_mode & 0o777)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def sync_site(repo, cards, state_file):
    tracked = git_paths(repo, "ls-files", "-z")
    changed = git_paths(repo, "diff", "HEAD", "--name-only", "-z")
    managed = json.loads(state_file.read_text()) if state_file.exists() else {}
    matches = {}
    for card, body in cards:
        relative = NOVEL.joinpath(*card.parents, card.title + ".md")
        if relative in tracked:
            matches.setdefault(relative, []).append(body)

    written = 0
    for relative, bodies in matches.items():
        path = repo / relative
        if len(bodies) != 1 or not path.is_file() or path.resolve() != path:
            print(f"Skipped ambiguous or missing site file: {relative}", flush=True)
            continue
        current = path.read_bytes()
        before = digest(current)
        if relative in changed and before != managed.get(str(relative)):
            print(f"Skipped independently edited site file: {relative}", flush=True)
            continue
        body = bodies[0]
        old_body = ESCAPED_PUNCTUATION.sub(r"\1", current.decode("utf-8")).strip()
        if body == old_body:
            continue
        if path.read_bytes() != current:
            print(f"Skipped site file changed during sync: {relative}", flush=True)
            continue
        # Match the escaping expected by the existing Scrivener output reader.
        escaped = "".join("\\" + char if char in SCRIVENER_ESCAPES else char for char in body)
        data = (escaped + "\n").encode("utf-8")
        replace_file(path, data)
        managed[str(relative)] = digest(data)
        replace_file(state_file, json.dumps(managed, indent=2).encode("utf-8"))
        written += 1
    return written


def sync(args):
    source = fingerprint(args.project)
    binder = Binder(args.project)
    cards = []
    for card in binder.cards:
        if card.parents and card.parents[0] in SITE_FOLDERS and card.is_text:
            cards.append((card, clean_body(read_text(card))))
    if source != fingerprint(args.project):
        print("Scrivener saved during export. Will retry on the next run.", flush=True)
        return

    reader = reader_copy(cards)
    if not args.reader.exists() or args.reader.read_bytes() != reader:
        replace_file(args.reader, reader)
        print("Refreshed Proton Drive reader copy.", flush=True)
    if args.repo:
        count = sync_site(args.repo, cards, args.state / "site.json")
        if count:
            print(f"Refreshed {count} local site document(s).", flush=True)
    replace_file(args.state / "last-success", datetime.now(timezone.utc).isoformat().encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--repo", type=lambda value: Path(value).resolve())
    args = parser.parse_args()
    with (args.state / "sync.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sync(args)


if __name__ == "__main__":
    try:
        main()
    except BlockingIOError:
        print("Another sync is already running.")
    except (ScrivError, OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
