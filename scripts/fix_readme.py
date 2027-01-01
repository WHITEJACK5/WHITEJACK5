"""Rebuild README.md from the Late Edition template.

Edits this generator (not README.md) so changes survive regeneration.
Preserves any content between <!-- REPOS:START --> and <!-- REPOS:END -->,
which scripts/update_repos.py owns.

The copy mirrors the portfolio's content.ts (single source of truth):
handle-only identity, "Tackling the stride", the three flagships with their
measured numbers, five credentials, six skill folders, four working rules.
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"

PLATES = [
    "assets/masthead.svg",
    "hd/who.svg",
    "hd/work.svg",
    "hd/commits.svg",
    "hd/toolbox.svg",
    "hd/signal.svg",
    "year.svg",
    "stats.svg",
    "streak.svg",
    "langs.svg",
]
missing_plates = [p for p in PLATES if not (ROOT / p).exists()]
if missing_plates:
    raise SystemExit(
        "missing plates: " + ", ".join(missing_plates)
        + " - run scripts/plates.py and scripts/generate_stats.py first"
    )

existing = README.read_text(encoding="utf-8") if README.exists() else ""
m = re.search(r"<!-- REPOS:START -->(.*?)<!-- REPOS:END -->", existing, re.S)
repos_inner = m.group(1) if m else "\n"

PORTFOLIO = "https://bharadwajareddy-portfolio.vercel.app"
RESUME = f"{PORTFOLIO}/resume.pdf"
GITHUB = "https://github.com/WHITEJACK5"
LINKEDIN = "https://www.linkedin.com/in/devireddybharadwaja"
LEETCODE = "https://leetcode.com/u/devireddy5"
INSTAGRAM = "https://www.instagram.com/futurebug5"
EMAIL = "bharadwajareddydevireddy@gmail.com"
MAILTO = f"mailto:{EMAIL}"

body = f"""<img src="./assets/masthead.svg" width="846" alt="WHITEJACK5: Tackling the stride. Applied AI engineer &amp; full-stack builder. Fraud risk engines, calibrated models, interfaces that make them usable. Open to internships and AI engineering roles. B.Tech in Artificial Intelligence &amp; ML, RAIT, Navi Mumbai, 2024–2028. GPA 8.8/10." />

[Portfolio]({PORTFOLIO}) / [Résumé]({RESUME}) / [GitHub]({GITHUB}) / [LinkedIn]({LINKEDIN}) / [LeetCode]({LEETCODE}) / [Instagram]({INSTAGRAM}) / [Email]({MAILTO})

<img src="./hd/who.svg" width="846" alt="Chapter 01, Who: The person behind the numbers." />

I turn messy data into systems that are truly *measurable*, fraud risk engines scored in milliseconds, calibrated on numbers you can re-derive.

I build the interfaces that make those systems actually *usable*, APIs, ledgers, dashboards, verdicts.

Fraud graphs, calibrated credit risk, citation-grounded retrieval, all of it built while *tackling* the stride.

**Record.** B.Tech in Artificial Intelligence & ML, Ramrao Adik Institute of Technology (RAIT), Navi Mumbai, 2024–2028, GPA 8.8/10. Fourth place, Arohan 2.0 national-level hackathon (2025).

**Working rules**

1. **Reproducible evaluation before optimization.** A number you cannot re-derive is not a result.
2. **Explainability is part of the model, not a wrapper.** If nobody can say why a transaction was held, the score is not usable.
3. **Document the limits.** A prototype that admits its failure modes is more useful than one that overstates its accuracy.
4. **Small, testable slices.** A change that can be reviewed can be trusted.

<img src="./hd/work.svg" width="846" alt="Chapter 02, Work: Systems that survive review." />

### TRACER

Real-time mule-ring defense for UPI payments, built for Razorpay Buildathon 2026. Graph topology goes first: NetworkX flags devices fanning out across four or more payment identities and same-amount repeat smurfing. XGBoost scores graph and velocity features, SHAP attributes the score, and a bounded agent can only approve, challenge, or hold. Every action lands in a hash-chained audit ledger.

Sequential scoring runs at p50 53.3 ms and p95 69.7 ms (18 req/s; 26 req/s concurrent). On the synthetic benchmark AUPRC is 0.095 against a 0.086 baseline, about 83% of the 0.114 Bayes ceiling; 179 tests back it up (156 pytest, 17 Vitest, 6 Playwright end-to-end). Defense-only: it scores risk, it does not intercept payment rails.

Python, FastAPI, XGBoost, SHAP, NetworkX, Next.js, Docker. [Repository](https://github.com/WHITEJACK5/TRACER-Real-Time-Mule-Ring-Defense)

### loan-default-risk

Leakage-audited probability of default on LendingClub loans. The 2.26M raw rows resolve to 1,345,310 loans; 151 raw columns are reduced to 24 origination-time features and split by time, not at random. On the 2017+ hold-out (225,611 loans) it scores ROC-AUC 0.6866, PR-AUC 0.351, Brier 0.158; validation PR-AUC is 0.3901. Isotonic calibration and a profit-first operating point at threshold 0.05 target a +$7.4M simulated policy value (simulated, not audited P&L). SHAP, PSI drift checks, MLflow tracking, FastAPI serving at p50 29 ms, 85 tests. Current release v2.1.0.

LightGBM, FastAPI, Docker, MLflow, SHAP. [Repository](https://github.com/WHITEJACK5/loan-default-risk) / [Live demo](https://whitejack5-loan-default-risk.hf.space)

### RegRAG

Citation-grounded retrieval over RBI retail-lending regulation and a synthetic internal policy. Four RBI documents plus the synthetic policy come to 230 chunks; BGE-M3 and BM25 candidates are fused with reciprocal rank fusion, Gemini answers in a structured shape, and a code-side quote validator checks every citation, allows one repair, then returns a code-built refusal. The build window ran 9 Nov to 6 Dec 2026 and is complete; it runs locally or in Docker, with no public host.

On the 40-question golden set, Recall@6 moves from 0.901 to 0.943, MRR from 0.691 to 0.849, nDCG@6 from 0.717 to 0.853. Citation validity is 88/88 and prompt-injection resistance is 10/10; it refuses 6 of 7 unanswerable questions and 0 of 32 answerable ones. Faithfulness lands at 0.7879 (26/33) against a 0.90 gate and is reported as failed. Educational project, not legal or financial advice.

Python, BGE-M3, BM25, Gemini, Docker. [Repository](https://github.com/WHITEJACK5/RegRAG)

### Also on GitHub

<!-- REPOS:START -->{repos_inner}<!-- REPOS:END -->

<img src="./hd/commits.svg" width="846" alt="Chapter 03, Commits: The graph is the ledger." />

<img src="./year.svg" width="846" alt="Contribution calendar for the last 365 days, one cell per day shaded by contribution count." />

<img src="./stats.svg" width="417" alt="Contributions, active days, peak week and a weekly bar sparkline for the last year." /> <img src="./streak.svg" width="417" alt="Longest and current contribution streaks, plus the last 28 days as cells." />

<img src="./langs.svg" width="846" alt="Languages by bytes as a stacked bar and rows, and primary language by repository as bars." />

The four data plates regenerate every three hours from the public GitHub GraphQL API. Zero days are drawn, not hidden.

<img src="./hd/toolbox.svg" width="846" alt="Chapter 04, Toolbox: The machine room." />

### Certifications

- **2026.07**: [Machine Learning Specialization](https://www.coursera.org/account/accomplishments/specialization/certificate/RGRXEIYVHS9F), Stanford Online, DeepLearning.AI
- **2026.08**: [Generative AI with LLMs](https://www.coursera.org/account/accomplishments/certificate/UUN6M8M8UC5E), DeepLearning.AI, AWS
- **2026.08**: [Retrieval-Augmented Generation](https://www.coursera.org/account/accomplishments/certificate/QJZSNQS6ARBG), DeepLearning.AI
- **2026.12**: [Goldman Sachs Operations Job Simulation](https://www.theforage.com/completion-certificates/MBA4MnZTNFEoJZGnk/wNge9cjzNTXD2acrv_MBA4MnZTNFEoJZGnk_6a659702e22952070f48ae81_1798133566659_completion_certificate.pdf), Forage
- **2026.12**: [Financial Markets](https://coursera.org/verify/KBOFGS6TQ0GV), Yale University, Coursera

### Skills

- `languages/` Python, SQL, Java, C, C++. Explored: TypeScript, JavaScript, PHP, PowerShell.
- `ml/` scikit-learn, XGBoost, LightGBM, SHAP, MLflow, Evidently. Explored: PyTorch, TensorFlow, Keras, NetworkX, Pandas, NumPy.
- `llm/` LangChain, LangGraph, Vector DBs.
- `backend/` FastAPI, Flask, Node.js, PostgreSQL, MongoDB. Explored: Express, Spring, SQLite, Supabase, Firebase, Neo4j, Prisma, OpenStack, Apache Tomcat, Apache Maven.
- `frontend/` React, Next.js, Tailwind CSS. Explored: ReactFlow, Flutter, Vite, EJS.
- `quality-devops/` Docker, GitHub Actions, Git, pytest, Playwright.

<img src="./hd/signal.svg" width="846" alt="Chapter 05, Signal: Let's build something measurable and explainable. Open to internships and AI engineering roles." />

The fastest way to reach me is [bharadwajareddydevireddy@gmail.com]({MAILTO}). Elsewhere: [Portfolio]({PORTFOLIO}) / [Résumé]({RESUME}) / [GitHub]({GITHUB}) / [LinkedIn]({LINKEDIN}) / [LeetCode]({LEETCODE}) / [Instagram]({INSTAGRAM}).

B.Tech in Artificial Intelligence & ML, 2028. Open to internships and AI engineering roles.
"""

# Template checks before writing: facts and banned content live outside the
# auto-owned REPOS block, so a stale synced table cannot trip these.
BANNED = [
    "Computer Engineering",  # degree wording: B.Tech in Artificial Intelligence & ML
    "Devireddy Bharadwaja",  # handle-only visible identity
    "creation-of-adam",
    "img.shields.io",
    "quotes-github-readme",
    "white-collars",
    "DYNAMIC-QR",
    "project-a",
    "rag-basics",
    "ML_project",
]
checkable = re.sub(
    r"<!-- REPOS:START -->.*?<!-- REPOS:END -->", "", body, flags=re.S
).lower()
hits = [b for b in BANNED if b.lower() in checkable]
if hits:
    raise SystemExit("template contains banned text: " + ", ".join(hits))
if body.count("<!-- REPOS:START -->") != 1 or body.count("<!-- REPOS:END -->") != 1:
    raise SystemExit("REPOS markers must appear exactly once in the template")
cert_rows = len(re.findall(r"^- \*\*20\d\d\.\d\d\*\*:", body, re.M))
if cert_rows != 5:
    raise SystemExit(f"expected 5 certification rows, found {cert_rows}")

README.write_text(body, encoding="utf-8")
print(f"wrote {README} ({README.stat().st_size:,} bytes)")

back = README.read_text(encoding="utf-8")
missing = [
    r for r in sorted(set(re.findall(r'src="\./([^"]+)"', back)))
    if not (ROOT / r).exists()
]
local_imgs = sorted(set(re.findall(r'src="\./([^"]+)"', back)))
print("local images referenced:", len(local_imgs))
print("missing local image files:", missing or "none")
print("repos markers:", "<!-- REPOS:START -->" in back and "<!-- REPOS:END -->" in back)
print("cert rows:", cert_rows)
print("handle-only identity:", "Devireddy" not in back)
