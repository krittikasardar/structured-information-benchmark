# GitHub Collaboration Workflow

## Branching Strategy

```
main
 └── dev
      ├── feature/data-preparation
      ├── feature/sql-groundtruth
      ├── feature/llm-experiments
      ├── feature/evaluation
      └── sprint2, sprint3, ...
```

- **`main`** — Only stable, reviewed, working code. Never push directly.
- **`dev`** — Integration branch. Merge feature branches here first.
- **`feature/<name>`** — One branch per task or feature.
- **`sprint2`, `sprint3`** — Sprint-level snapshots (optional).

---

## Step-by-Step Git Commands

### First-time setup (one person does this)

```bash
# 1. Go into your project folder
cd imdb_benchmark

# 2. Initialize Git
git init

# 3. Stage all files
git add .

# 4. First commit
git commit -m "Initial project structure"

# 5. Create main branch (Git default might be 'master')
git branch -M main

# 6. Connect to your GitHub repo (replace URL)
git remote add origin https://github.com/<your-username>/imdb_benchmark.git

# 7. Push to GitHub
git push -u origin main
```

### Everyone else: clone the repo

```bash
git clone https://github.com/<your-username>/imdb_benchmark.git
cd imdb_benchmark
```

---

### Daily workflow: create a feature branch

```bash
# 1. Make sure you're on main and it's up to date
git checkout main
git pull origin main

# 2. Create your feature branch
git checkout -b feature/sql-groundtruth

# 3. Work on your files...

# 4. Stage your changes
git add src/generate_sql_groundtruth.py tasks/

# 5. Commit with a clear message
git commit -m "Add SQL ground truth generation for aggregation tasks"

# 6. Push your branch to GitHub
git push origin feature/sql-groundtruth
```

---

### Opening a Pull Request (PR)

1. Go to your GitHub repo
2. Click **"Compare & pull request"** (GitHub shows this automatically)
3. Set base branch to `dev` (not `main`!)
4. Write a short description of what you changed
5. Assign a teammate as reviewer
6. Click **"Create pull request"**

---

### After your PR is approved

```bash
# Switch back to dev and pull the merged changes
git checkout dev
git pull origin dev
```

---

## Commit Message Conventions

Use clear prefixes so the team knows what changed:

| Prefix | When to use |
|---|---|
| `feat:` | New feature or script |
| `fix:` | Bug fix |
| `data:` | Data-related changes |
| `docs:` | Documentation updates |
| `refactor:` | Code cleanup, no behavior change |
| `eval:` | Evaluation-related changes |

**Examples:**
```
feat: add multi-hop benchmark tasks
fix: handle NULL values in SQL executor
data: add sample processed titles CSV
docs: update README with quickstart steps
eval: add F1 score metric to evaluate_results.py
```

---

## What to commit vs what NOT to commit

### ✅ Always commit:
- Python scripts (`src/*.py`)
- Config files (`config.yaml`, `.env.example`)
- Task definitions (`tasks/*.json`)
- Prompt templates (`prompts/*.txt`)
- Small sample files (`sample_*.csv`)
- Documentation (`docs/*.md`, `README.md`)
- `requirements.txt`, `.gitignore`

### ❌ Never commit:
- `.env` (real API keys)
- `data/raw/*.tsv` (large IMDb files, 100MB+)
- `database/*.db` (SQLite database, can be reproduced)
- `outputs/*.csv` (LLM raw outputs, can be reproduced)
- `data/synthetic/*.csv` (except samples)
- `venv/` folder
- `__pycache__/` folders
