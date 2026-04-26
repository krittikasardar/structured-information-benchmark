# Benchmark for Structured Information Processing in Large Language Models

> University of Mannheim - Team Project FSS 2026  
> School of Business Informatics and Mathematics  
> Supervisor: Dr. Sven Hertling

## Project Overview

This project builds a **benchmark pipeline** to evaluate how well Large Language Models (LLMs) handle structured information tasks — compared to using SQL queries on a real relational database.

The core hypothesis: tasks that are **hard for LLMs alone** (aggregations, multi-hop queries, large data) become **easy and reliable** when an LLM is combined with a structured database (Text2SQL approach).


## Pipeline Flow

```
Raw IMDb Data
     │
     ▼
Cleaned IMDb Subset  ──────────────────────────────────────┐
     │                                                       │
     ▼                                                       │
Synthetic Data                                   Unstructured Wikipedia Data
     │                                                       │
     ▼                                                       │
SQLite Database ◄──────────────────────────────────────────┘
     │
     ├──► Benchmark Tasks (natural language questions)
     │         │
     │         ├──► SQL Ground Truth Answers
     │         │
     │         └──► LLM Prompts  ──► LLM Output
     │
     ▼
Evaluation Table (SQL answer vs LLM answer)
```

## Folder Structure

```
structured-information-benchmark/
│
├── data/
│   ├── raw/                          # Original datasets (large raw files not pushed)
│   ├── processed/                    # Cleaned IMDb subset files
│   ├── synthetic/                    # Synthetic benchmark data from preparation/team
│   ├── unstructured/                 # Wikipedia text, HTML, screenshots, other formats
│   │   ├── wikipedia_text/
│   │   └── wikipedia_html/
│   └── benchmark_tasks/              # Task definitions with SQL links
│
├── database/                         # Local SQLite files (not pushed)
├── sql/
│   └── ground_truth_queries/         # SQL files used for factual answer generation
├── prompts/
│   └── task_prompts/                 # Reusable prompts for experiments
├── results/
│   ├── sql_ground_truth/             # SQL output answer keys
│   ├── llm_outputs/
│   │   └── gpt_5_3/                  # Model-specific LLM responses
│   └── evaluation/                   # Comparison tables and metrics
├── notebooks/                        # Exploratory notebooks
├── src/                              # Python pipeline scripts
│   ├── data_preparation.py
│   ├── synthetic_data_preparation.py
│   ├── create_database.py
│   ├── generate_sql_groundtruth.py
│   ├── run_llm_experiments.py
│   └── evaluate_results.py
├── docs/                             # Team docs and workflow notes
├── config.yaml                       # Central configuration file
├── main.py                           # Pipeline entry point
├── requirements.txt                  # Python dependencies
├── .env.example                      # API key placeholders (never real keys)
└── .gitignore
```

## Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/<your-org>/structured-information-benchmark.git
cd structured-information-benchmark
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows (Git Bash)
source venv/Scripts/activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Edit .env and fill in your API keys
```

### 5. Download IMDb data
Visit https://datasets.imdbws.com/ and download:
- `title.basics.tsv.gz`
- `title.ratings.tsv.gz`
- `name.basics.tsv.gz`
- `title.crew.tsv.gz`
- `title.principals.tsv.gz`

Place the extracted `.tsv` files in `data/raw/`.

### 6. Run the full pipeline
```bash
python main.py
```

Or run individual steps:
```bash
python src/data_preparation.py
python src/create_database.py
python src/generate_sql_groundtruth.py
python src/run_llm_experiments.py
python src/evaluate_results.py
```

## Benchmark Task Categories

| Category | Description | Example |
|---|---|---|
| **Aggregation** | Count, sum, average over many records | "How many movies were released after 2010 with rating > 8?" |
| **Multi-hop** | Join across multiple tables | "Who directed the highest-rated movie from 2019?" |
| **Large data** | Queries over full dataset | "List the top 5 genres by average rating since 2000" |
| **Format variation** | Different input representations | Provide data as CSV vs JSON vs prose |
| **Filtering** | Complex WHERE conditions | "Find all movies longer than 150 min with 10,000+ votes" |


## Approaches Compared

| Approach | Method |
|---|---|
| **A — LLM only** | Feed raw data + question directly to LLM |
| **B — Structured detour** | LLM generates SQL → execute on SQLite → LLM formats answer |

---

## GitHub Collaboration

- `main` branch: stable, reviewed code only
- `dev` branch: integration branch for all features
- Feature branches: `feature/<name>` (e.g. `feature/sql-groundtruth`)
- Sprint branches: `sprint2`, `sprint3`, etc.

See `docs/github_workflow.md` for full branching guide.


## Team

| Name | Role |
|---|---|
| *(your name)* | Structured data pipeline & benchmark tasks |
| *(teammate)* | LLM experiments & evaluation |
| *(teammate)* | Synthetic data & Wikipedia integration |


## Important Notes

- **Never commit** real API keys, `.env` files, large datasets, `.db` files, or model outputs
- **Only commit** code, config, task definitions, prompts, small sample files, and evaluation reports
- All large files are listed in `.gitignore`
