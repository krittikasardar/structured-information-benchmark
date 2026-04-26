# IMDb Benchmark Tasks v1 Summary

## Dataset

The benchmark uses a preprocessed IMDb movie subset. The structured data is used to generate SQL-based ground truth answers.

## Task Selection

Benchmark version 1 contains three selected tasks from the initial Sprint 1 experiments. These tasks were selected because the LLM struggled with them and they require exact structured reasoning.

## Included Tasks

| Task ID | Task Name | Category | Why It Is Difficult |
|---|---|---|---|
| T01 | Exclusive top 3 movies per genre | Ranking + set exclusion | Requires ranking within each genre and excluding movies that appear in multiple genre top-3 lists. |
| T02 | Median runtime above yearly average | Multi-step numerical aggregation + median | Requires calculating yearly averages, filtering above-average movies, checking minimum count, and computing medians. |
| T03 | Actor genre span and votes | Cross-entity reasoning + text parsing + aggregation + ranking | Requires parsing actors, splitting genres, aggregating votes, counting distinct genres, and finding the highest-rated movie. |

## Stored Files

| Component | Location |
|---|---|
| Benchmark tasks | `data/benchmark_tasks/imdb_tasks_v1.csv` |
| SQL queries | `sql/ground_truth_queries/` |
| SQL results | `results/sql_ground_truth/` |
| LLM outputs | `results/llm_outputs/gpt_5_3/` |
| Evaluation file | `results/evaluation/imdb_tasks_v1_evaluation.csv` |

## Next Steps

1. Compare each LLM output with its SQL ground-truth result.
2. Mark each task as correct, partial, or incorrect.
3. Assign error types such as failed exclusion, wrong aggregation, missed filter, or hallucination.
4. Repeat the same tasks on another model or input format.
5. Use the same structure for Wikipedia/unstructured data experiments.
