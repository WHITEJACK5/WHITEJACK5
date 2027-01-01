#!/usr/bin/env python3
"""Update README.md with the newest public repositories that are worth listing.

Fetches repos via the GitHub API (sorted by created, newest first), then skips:

  - forks, archived and private repos
  - the profile repo itself
  - HIDDEN_REPOS from the portfolio (scratch repos and things not featured)
  - FEATURED repos, which are written out in full in the Work chapter
  - anything that already appears in README.md outside the REPOS block

It takes the newest 6 and rewrites ONLY the content between <!-- REPOS:START -->
and <!-- REPOS:END --> as a Markdown table (Repository | About | Language).

Uses only the standard library. Reads GITHUB_TOKEN / GH_TOKEN and GH_LOGIN from
env.
"""

import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START = "<!-- REPOS:START -->"
END = "<!-- REPOS:END -->"

# Mirrors HIDDEN_REPOS in whitejack5/src/lib/github-data.ts: the profile repo
# and scratch/unfeatured repos never belong in the public index.
HIDDEN_REPOS = {
    "whitejack5",
    "rag-basics",
    "ml_project",
    "project-a",
    "white-collars",
    "dynamic-qr",
}

# The three flagships are written out in full in the Work chapter.
FEATURED_REPOS = {
    "tracer-real-time-mule-ring-defense",
    "loan-default-risk",
    "regrag",
}
FEATURED_REPOS_LC = {r.lower() for r in FEATURED_REPOS}


def fetch_repos(login: str, token: str | None) -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        params = urllib.parse.urlencode(
            {"type": "owner", "sort": "created", "direction": "desc", "per_page": 100, "page": page}
        )
        url = f"https://api.github.com/users/{login}/repos?{params}"
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "profile-readme-updater",
                **({"Authorization": f"Bearer {token}"} if token else {}),
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            batch = json.load(resp)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def clean_description(desc: str | None) -> str:
    text = re.sub(r"\s+", " ", desc or "").strip()
    if not text:
        return "No description yet."
    return text.replace("|", "\\|")


def build_table(repos: list[dict], login: str, skip: set[str]) -> str:
    profile = login.lower()
    ordered = sorted(repos, key=lambda r: r.get("created_at") or "", reverse=True)
    rows = []
    for r in ordered:
        name = r.get("name", "")
        key = name.lower()
        if r.get("fork") or r.get("archived") or r.get("private"):
            continue
        if key == profile or key in HIDDEN_REPOS or key in FEATURED_REPOS_LC or key in skip:
            continue
        url = r.get("html_url", "")
        about = clean_description(r.get("description"))
        lang = r.get("language") or "—"
        rows.append(f"| [{name}]({url}) | {about} | {lang} |")
        if len(rows) >= 6:
            break
    if not rows:
        return "\n_No repositories found._\n"
    header = "| Repository | About | Language |\n| :-- | :-- | :-- |"
    return "\n" + header + "\n" + "\n".join(rows) + "\n"


def main() -> int:
    login = os.environ.get("GH_LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER")
    if not login:
        print("GH_LOGIN is required", file=sys.stderr)
        return 2
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    repos = fetch_repos(login, token)
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(START)}.*?{re.escape(END)}", re.S)
    if not pattern.search(text):
        print("REPOS markers not found in README.md", file=sys.stderr)
        return 1

    # Do not repeat a repository that the hand-written README already links to
    # outside the synced block.
    outside = pattern.sub("", text).lower()
    skip = {
        name.lower()
        for name in re.findall(r"github\.com/[\w.-]+/([\w.-]+)", outside)
        if name.lower() not in {login.lower()}
    }
    table = build_table(repos, login, skip)

    new = pattern.sub(lambda _m: f"{START}{table}{END}", text, count=1)
    if new != text:
        README.write_text(new, encoding="utf-8")
        print("README.md updated")
    else:
        print("README.md unchanged")
    listed = [line.split("](")[0].lstrip("| [") for line in table.splitlines()[2:] if line.startswith("| [")]
    print("synced repositories:", ", ".join(listed) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
