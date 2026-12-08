#!/usr/bin/env python3
"""Propose README updates for omarchy-widgets. Read-only: prints a proposal, edits nothing.

Lists commits from the last N days and any milk.* widget folder the README does not mention,
so a weekly approval card can show "new this week" and "needs a README section" in one place.

Usage: readme-sync-proposal.py [--days 7] [--json]
"""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    log = git("log", f"--since={a.days} days ago", "--format=%h|%ad|%s", "--date=short", "main")
    commits = [dict(zip(("sha", "date", "subject"), l.split("|", 2))) for l in log.splitlines() if l]

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    widgets = sorted(p.name for p in ROOT.glob("milk.*") if p.is_dir())
    missing = [w for w in widgets if w not in readme]
    no_shot = [w for w in widgets if not (ROOT / "screenshots" / (w.split(".", 1)[1] + ".png")).exists()]

    out = {"days": a.days, "commits": commits, "widgets_missing_from_readme": missing, "widgets_without_screenshot": no_shot}
    if a.json:
        print(json.dumps(out, indent=2))
        return
    print(f"omarchy-widgets: last {a.days} days")
    print(f"Commits ({len(commits)}):")
    for c in commits:
        print(f"  {c['sha']} {c['date']} {c['subject']}")
    print("README needs a section for:", ", ".join(missing) or "nothing")
    print("Needs a screenshot:", ", ".join(no_shot) or "nothing")


if __name__ == "__main__":
    main()
