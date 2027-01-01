"""Generate the profile README's data plates as static SVG.

No third-party widget service is involved: this script is the whole data
source. Standard library only (urllib + the local platekit module), so there
is nothing to install in CI.

Four plates, in the portfolio's Late Edition paper style:

  year.svg    846x244   audit.log, one 12px cobalt cell per day
  stats.svg   417x224   totals.dat, contributions / active days / peak week
  streak.svg  417x224   streak.dat, longest + current run and last 28 days
  langs.svg   846x244   langs.dat, bytes by language and primary language

Two determinism traps, both handled here:

1. contributionsCollection is pinned to whole UTC days. Left alone it measures
   "the past year" from the moment of the request, so two runs minutes apart
   bucket days into different weeks and the output shifts every run.
2. Repositories are filtered to privacy: PUBLIC. A personal token sees private
   repos and the workflow's does not, so without the filter the numbers depend
   on who ran the script.
"""

import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

from platekit import (
    CELL,
    CELL_STROKE,
    COBALT,
    COBALT_DEEP,
    DIM,
    INK,
    INK2,
    LINE,
    LINE2,
    ROOT,
    card,
    svg_open,
    text,
)

API = "https://api.github.com/graphql"
MONTHS = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Categorical colours for the language bar. Fixed per language so the bar,
# the legend and the repository bars agree; anything else falls back to the
# neutral line tone.
LANG_COLORS = {
    "Python": COBALT,
    "Jupyter Notebook": "#547BE8",
    "JavaScript": INK,
    "TypeScript": COBALT_DEEP,
    "HTML": LINE2,
    "EJS": "#B5C2DD",
}
OTHER_COLOR = LINE


# ---------------------------------------------------------------- api


def token() -> str:
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not t:
        sys.exit("GITHUB_TOKEN is required")
    return t.strip()


def login() -> str:
    return os.environ.get("GH_LOGIN", "WHITEJACK5").strip()


def gql(query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token()}",
            "User-Agent": "profile-readme-stats",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(f"GraphQL error: {body['errors']}")
    return body["data"]


def utc_window():
    """Pin to whole UTC days - determinism trap 1."""
    now = dt.datetime.now(dt.timezone.utc)
    to = now.replace(hour=23, minute=59, second=59, microsecond=0)
    frm = (now - dt.timedelta(days=364)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    return frm, to


# ---------------------------------------------------------------- helpers


def write(name: str, body: str) -> None:
    p = ROOT / name
    p.write_text(body + "</svg>\n", encoding="utf-8")
    print(f"{name:14} {p.stat().st_size:>7,} bytes")


def level(v: int, top: int) -> int:
    """0 for a quiet day, then 1..4 on a square-root scale of the busiest day."""
    if v <= 0:
        return 0
    frac = (v / (top or 1)) ** 0.5
    return min(4, 1 + int(frac * 4))


def month_day(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return f"{MONTHS[d.month]} {d.day}"


def month_day_year(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return f"{MONTHS[d.month]} {d.day}, {d.year}"


def short_range(a: str, b: str) -> str:
    da, db = dt.date.fromisoformat(a[:10]), dt.date.fromisoformat(b[:10])
    if da.year == db.year:
        return f"{month_day(a)} to {month_day(b)}, {db.year}"
    return f"{month_day(a)} to {month_day(b)}"


def card_header(w: int, filename: str, meta: str, pad: int) -> str:
    s = text(pad, 38, filename, 13, 700, INK, cls="m")
    s += text(w - pad, 38, meta, 11, 400, DIM, anchor="end", cls="m")
    s += f'<line x1="{pad}" y1="52" x2="{w - pad}" y2="52" stroke="{INK}" stroke-width="1"/>'
    return s


def cell_rect(x: float, y: float, size: float, lv: int) -> str:
    if lv == 0:
        return (
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:g}" height="{size:g}" '
            f'rx="2.4" fill="{CELL[0]}" stroke="{CELL_STROKE}" stroke-width="0.8"/>'
        )
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:g}" height="{size:g}" '
        f'rx="2.4" fill="{CELL[lv]}"/>'
    )


def lang_color(name: str) -> str:
    return LANG_COLORS.get(name, OTHER_COLOR)


# ---------------------------------------------------------------- the year


def year_svg(days, totals) -> str:
    """audit.log: one cell per day, anchored to the real calendar.

    Row = weekday (Mon=0), column = week number. Deriving the offset from the
    first day's weekday is what keeps the month labels honest - assuming 7
    cells per column from index 0 silently shifts every month by a few days.
    """
    w, h = 846, 244
    pad = 32
    x0, y0 = 64, 90
    cs, gap = 11.6, 2.6
    pitch = cs + gap
    weeks = 53

    title = (
        f"Contribution calendar for the last {len(days)} days: "
        f"{totals['total']:,} contributions on {totals['active_days']} active days."
    )
    s = svg_open(w, h, title, ["m400", "m700"])
    s += card(w, h)
    s += card_header(w, "audit.log", f"{len(days)} days, github.com/WHITEJACK5", pad)

    first = dt.date.fromisoformat(days[0]["date"])
    offset = first.weekday()  # Monday=0
    top = max((d["count"] for d in days), default=0) or 1

    buckets = {lv: [] for lv in range(5)}
    month_marks = []
    prev_month = None
    for i, d in enumerate(days):
        date = dt.date.fromisoformat(d["date"])
        if date.month != prev_month:
            month_marks.append(((i + offset) // 7, MONTHS[date.month]))
            prev_month = date.month
        col = (i + offset) // 7
        row = (i + offset) % 7
        if col >= weeks:
            continue
        buckets[level(d["count"], top)].append((x0 + col * pitch, y0 + row * pitch))

    # Month labels at the column where each month actually begins; skip any
    # that would run past the plate or crowd the previous label.
    last_x = None
    for col, label in month_marks:
        x = x0 + col * pitch
        if x + len(label) * 0.6 * 11 > w - pad:
            continue
        if last_x is not None and x < last_x + 34:
            continue
        s += text(x, 78, label, 11, 400, DIM, cls="m")
        last_x = x

    for row, label in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
        y = y0 + row * pitch + cs * 0.78
        s += text(56, y, label, 10.5, 400, DIM, anchor="end", cls="m")

    for lv in (1, 2, 3, 4):
        if not buckets[lv]:
            continue
        s += f'<g fill="{CELL[lv]}">'
        for x, y in buckets[lv]:
            s += (
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{cs}" height="{cs}" rx="2.4"/>'
            )
        s += "</g>"
    if buckets[0]:
        s += f'<g fill="{CELL[0]}" stroke="{CELL_STROKE}" stroke-width="0.8">'
        for x, y in buckets[0]:
            s += (
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{cs}" height="{cs}" rx="2.4"/>'
            )
        s += "</g>"

    # Footer: the totals on the left, the less-to-more legend on the right.
    fy = 219
    summary = f"{totals['total']:,} contributions, {totals['active_days']} active days"
    s += text(pad, fy, summary, 10.5, 400, DIM, cls="m")
    lc, lg = 10, 3
    legend_w = len(CELL) * lc + (len(CELL) - 1) * lg
    cells_x0 = w - pad - 25.2 - 8 - legend_w
    for i, color in enumerate(CELL):
        cx = cells_x0 + i * (lc + lg)
        if i == 0:
            s += (
                f'<rect x="{cx:.2f}" y="209" width="{lc}" height="{lc}" rx="2.4" '
                f'fill="{color}" stroke="{LINE}" stroke-width="0.8"/>'
            )
        else:
            s += (
                f'<rect x="{cx:.2f}" y="209" width="{lc}" height="{lc}" rx="2.4" '
                f'fill="{color}"/>'
            )
    s += text(cells_x0 - 8, fy, "less", 10.5, 400, DIM, anchor="end", cls="m")
    s += text(w - pad, fy, "more", 10.5, 400, DIM, anchor="end", cls="m")
    return s


# ---------------------------------------------------------------- totals


def stats_svg(totals, streak) -> str:
    """totals.dat: three honest figures and the weekly bar sparkline.

    A weekly aggregate is where bars are defensible: daily counts are sparse
    and discrete, so a line through 0, 0, 11, 0 would claim values that never
    existed.
    """
    w, h = 417, 224
    weeks = totals["weeks"]
    peak = max(weeks) if weeks else 0
    active_weeks = sum(1 for v in weeks if v > 0)
    title = (
        f"{totals['total']:,} contributions on {totals['active_days']} active days "
        f"in the last year; the busiest week had {peak}."
    )
    s = svg_open(w, h, title, ["b400", "b600", "b800", "m400", "m700"])
    s += card(w, h)
    s += card_header(w, "totals.dat", "last 365 days", 26)

    figures = [
        (26, f"{totals['total']:,}", "contributions"),
        (168, f"{totals['active_days']:,}", "active days"),
        (280, f"{peak:,}", "peak week"),
    ]
    for x, value, label in figures:
        s += text(x, 102, value, 46, 800, INK, tracking=-0.04)
        s += text(x, 123, label, 13, 400, DIM)

    bx, base_y, bw_total, bh_max = 26, 180, 365, 38
    s += (
        f'<line x1="{bx}" y1="{base_y}" x2="{bx + bw_total}" y2="{base_y}" '
        f'stroke="{LINE}" stroke-width="1"/>'
    )
    top = peak or 1
    slot = bw_total / max(1, len(weeks))
    bar_w = max(2.4, slot - 2.2)
    for i, v in enumerate(weeks):
        if v <= 0:
            continue
        bh = max(1.5, (v / top) * bh_max)
        x = bx + i * slot + (slot - bar_w) / 2
        s += (
            f'<rect x="{x:.2f}" y="{base_y - bh:.2f}" width="{bar_w:.2f}" '
            f'height="{bh:.2f}" rx="1.2" fill="{COBALT}"/>'
        )

    s += text(26, 202, f"weekly contributions, peak {peak}", 10.5, 400, DIM, cls="m")
    s += text(391, 202, f"{active_weeks} active weeks", 10.5, 400, DIM,
              anchor="end", cls="m")
    return s


# ---------------------------------------------------------------- streak


def streak_svg(days, streak) -> str:
    """streak.dat: longest and current runs, then the last 28 days as cells."""
    w, h = 417, 224
    title = (
        f"Longest streak {streak['longest']} days; current streak "
        f"{streak['current']} days; daily contributions for the last 28 days."
    )
    s = svg_open(w, h, title, ["b400", "b600", "b800", "m400", "m700"])
    s += card(w, h)
    s += card_header(w, "streak.dat", "day runs", 26)

    # Longest run
    s += text(26, 102, str(streak["longest"]), 46, 800, INK, tracking=-0.04)
    s += text(26, 123, "longest streak, days", 13, 600, INK2)
    if streak["longest"] and streak["longest_from"]:
        sub = short_range(streak["longest_from"], streak["longest_to"])
    else:
        sub = "no active day in window"
    s += text(26, 140, sub, 10.5, 400, DIM, cls="m")

    # Current run: a trailing run of active days ending today (UTC)
    s += text(222, 102, str(streak["current"]), 46, 800, INK, tracking=-0.04)
    s += text(222, 123, "current streak, days", 13, 600, INK2)
    if streak["current"] and streak["current_from"]:
        sub = f"since {month_day_year(streak['current_from'])}"
    else:
        last_active = next(
            (d["date"] for d in reversed(days) if d["count"] > 0), None
        )
        sub = (
            f"last active {month_day_year(last_active)}"
            if last_active
            else "no active day in window"
        )
    s += text(222, 140, sub, 10.5, 400, DIM, cls="m")

    # Last 28 days: columns, not a line; a zero day is visibly empty paper
    recent = days[-28:]
    r_top = max((d["count"] for d in recent), default=0) or 1
    cx0, cy0, cw, cg = 26, 163, 10.4, 2.636
    for i, d in enumerate(recent):
        x = cx0 + i * (cw + cg)
        s += cell_rect(x, cy0, cw, level(d["count"], r_top))

    s += text(26, 202, "last 28 days", 10.5, 400, DIM, cls="m")
    if recent:
        s += text(
            391, 202, short_range(recent[0]["date"], recent[-1]["date"]),
            10.5, 400, DIM, anchor="end", cls="m",
        )
    return s


# ---------------------------------------------------------------- languages


def langs_svg(user) -> str:
    """langs.dat: bytes by language and primary language by repository.

    `User.languages` does not exist in the schema - languages hang off each
    repository, so aggregate across the PUBLIC, non-fork repos. Summing edges
    (rather than taking each repo's top language) matches what GitHub's own
    language bar counts.
    """
    by_size: dict[str, int] = {}
    repo_counts: dict[str, int] = {}
    for r in user["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            by_size[name] = by_size.get(name, 0) + e["size"]
        if r["primaryLanguage"]:
            n = r["primaryLanguage"]["name"]
            repo_counts[n] = repo_counts.get(n, 0) + 1

    size_edges = sorted(by_size.items(), key=lambda kv: (-kv[1], kv[0]))
    total = sum(v for _, v in size_edges) or 1
    top = size_edges[:6]
    rest = sum(v for _, v in size_edges[6:])
    repo_total = sum(repo_counts.values()) or 1
    repo_rows = sorted(repo_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:3]

    w, h = 846, 244
    title = "Languages by bytes and primary language by repository."
    s = svg_open(w, h, title, ["b400", "b600", "m400", "m700"])
    s += card(w, h)
    s += card_header(w, "langs.dat", "public repositories, by bytes", 32)

    # Left: a single stacked share bar and six rows
    s += text(32, 79, "languages by bytes", 15, 600, INK)
    bar_x, bar_y, bar_h, bar_w = 32, 90, 12, 398
    segs = [(name, v) for name, v in top]
    if rest > 0:
        segs.append(("other", rest))
    cum = 0
    for i, (name, v) in enumerate(segs):
        start = bar_x + cum / total * bar_w
        cum += v
        end = bar_x + cum / total * bar_w
        gap = 2.0 if i < len(segs) - 1 else 0.0
        seg_w = max(1.5, end - start - gap)
        fill = OTHER_COLOR if name == "other" else lang_color(name)
        s += (
            f'<rect x="{start:.2f}" y="{bar_y}" width="{seg_w:.2f}" '
            f'height="{bar_h}" rx="2" fill="{fill}"/>'
        )

    for i, (name, v) in enumerate(top):
        y = 124 + i * 19
        s += (
            f'<rect x="32" y="{y - 9}" width="9" height="9" rx="2" '
            f'fill="{lang_color(name)}"/>'
        )
        s += text(49, y, name, 13, 400, INK)
        s += text(430, y, f"{v / total * 100:.1f}%", 12, 400, INK2,
                  anchor="end", cls="m")

    s += f'<line x1="446" y1="68" x2="446" y2="220" stroke="{LINE}" stroke-width="1"/>'

    # Right: primary language by repository, same colours as the bar
    rx0, rw = 464, 350
    s += text(rx0, 79, "primary language by repository", 15, 600, INK)
    for i, (name, n) in enumerate(repo_rows):
        y = 116 + i * 44
        s += text(rx0, y, name, 13, 400, INK)
        s += text(814, y, f"{n} / {repo_total}", 12, 400, DIM,
                  anchor="end", cls="m")
        bw = max(2.0, n / repo_total * rw)
        s += (
            f'<rect x="{rx0}" y="{y + 9}" width="{bw:.2f}" height="9" rx="2" '
            f'fill="{lang_color(name)}"/>'
        )
    return s


# ---------------------------------------------------------------- fetch


CONTRIB_Q = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from,to:$to){
      contributionCalendar{
        totalContributions
        weeks{ firstDay contributionDays{ date contributionCount } }
      }
    }
  }
}
"""

USER_Q = """
query($login:String!){
  user(login:$login){
    repositories(first:100,isFork:false,privacy:PUBLIC,ownerAffiliations:OWNER,
                 orderBy:{field:PUSHED_AT,direction:DESC}){
      nodes{
        name
        url
        description
        pushedAt
        stargazerCount
        forkCount
        isFork
        isArchived
        primaryLanguage{ name }
        languages(first:10,orderBy:{field:SIZE,direction:DESC}){
          edges{ size node{ name } }
        }
      }
    }
  }
}
"""


def flatten(weeks) -> list:
    days = []
    for w in weeks:
        for d in w["contributionDays"]:
            days.append({"date": d["date"], "count": d["contributionCount"]})
    return days


def weekly(days) -> list:
    weeks = []
    for i in range(0, len(days), 7):
        chunk = days[i:i + 7]
        weeks.append(sum(d["count"] for d in chunk))
    return weeks


def compute_streaks(days) -> dict:
    best = 0
    best_from = best_to = None
    run_start = None
    run_len = 0
    for d in days:
        if d["count"] > 0:
            if run_start is None:
                run_start = d["date"]
            run_len += 1
            if run_len > best:
                best, best_from, best_to = run_len, run_start, d["date"]
        else:
            run_start = None
            run_len = 0
    cur = 0
    cur_from = cur_to = None
    for d in reversed(days):
        if d["count"] > 0:
            cur += 1
            cur_from = d["date"]
            if cur_to is None:
                cur_to = d["date"]
        else:
            break
    return {
        "current": cur,
        "current_from": cur_from,
        "current_to": cur_to,
        "longest": best,
        "longest_from": best_from,
        "longest_to": best_to,
    }


def commit_if_changed(files) -> None:
    """Commit refreshed plates when run by GitHub Actions.

    A local run only writes the files; set STATS_COMMIT=1 to commit and push
    by hand. CI sets GITHUB_ACTIONS=true.
    """
    if not files:
        return
    q = subprocess.run(
        ["git", "status", "--porcelain", "--"] + files,
        capture_output=True, text=True, cwd=ROOT,
    )
    if not q.stdout.strip():
        print("no change - skipping commit")
        return
    if os.environ.get("STATS_COMMIT") != "1" and os.environ.get("GITHUB_ACTIONS") != "true":
        print("local run - files written, commit skipped (set STATS_COMMIT=1 to push)")
        return
    subprocess.run(["git", "config", "user.name", "github-actions[bot]"], check=True, cwd=ROOT)
    subprocess.run(
        ["git", "config", "user.email",
         "41898282+github-actions[bot]@users.noreply.github.com"], check=True, cwd=ROOT,
    )
    subprocess.run(["git", "add", "--"] + files, check=True, cwd=ROOT)
    subprocess.run(["git", "commit", "-m", "stats: refresh"], check=True, cwd=ROOT)
    subprocess.run(["git", "push"], check=True, cwd=ROOT)
    print("committed")


FILES = ["stats.svg", "streak.svg", "langs.svg", "year.svg"]


def safe_card(name: str, build) -> None:
    """A failure in one card must leave its previous SVG in place."""
    try:
        write(name, build())
    except Exception as e:  # noqa: BLE001 - one bad card must not sink the job
        print(f"warning: {name} not updated: {e}")


def main() -> None:
    who = login()
    frm, to = utc_window()
    print(f"window {frm:%Y-%m-%d} .. {to:%Y-%m-%d} (UTC, pinned)")

    days, cal = [], None
    try:
        c = gql(CONTRIB_Q, {"login": who, "from": frm.isoformat(),
                            "to": to.isoformat()})
        cal = c["user"]["contributionsCollection"]["contributionCalendar"]
        days = flatten(cal["weeks"])
    except Exception as e:  # noqa: BLE001
        print(f"warning: contributions fetch failed: {e}")

    user = None
    try:
        user = gql(USER_Q, {"login": who})["user"]
    except Exception as e:  # noqa: BLE001
        print(f"warning: repository fetch failed: {e}")

    if days:
        streak = compute_streaks(days)
        totals = {
            "total": cal["totalContributions"],
            "active_days": sum(1 for d in days if d["count"] > 0),
            "weeks": weekly(days),
        }
        print(
            f"contributions {totals['total']}, active days {totals['active_days']}, "
            f"peak week {max(totals['weeks'])}, longest {streak['longest']} "
            f"({streak['longest_from']}..{streak['longest_to']}), current {streak['current']}"
        )
        safe_card("stats.svg", lambda: stats_svg(totals, streak))
        safe_card("streak.svg", lambda: streak_svg(days, streak))
        safe_card("year.svg", lambda: year_svg(days, totals))

    if user:
        nodes = user["repositories"]["nodes"]
        print(f"public repositories {len(nodes)}")
        safe_card("langs.svg", lambda: langs_svg(user))

    commit_if_changed(FILES)


if __name__ == "__main__":
    main()

