"""
src/evaluate_results.py
=========================
Step 6: Compare LLM answers (A and B) against SQL ground truth.

Metrics:
- exact_match: 1 if the answer exactly matches ground truth (after normalization)
- partial_match: 1 if key numbers/entities appear in the answer
- f1_score: token-level F1 between ground truth and LLM answer

Output: results/evaluation/results.csv with all metrics per task and approach.
"""

import csv
import re
from pathlib import Path
from loguru import logger


# -------------------------------------------------------
# Normalization & Metrics
# -------------------------------------------------------

def normalize(text: str) -> str:
    """Lowercase, strip whitespace, remove punctuation for fair comparison."""
    text = str(text).lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


def exact_match(prediction: str, ground_truth: str) -> int:
    return int(normalize(prediction) == normalize(ground_truth))


def partial_match(prediction: str, ground_truth: str) -> int:
    """Check if any key tokens from ground truth appear in prediction."""
    gt_tokens = set(normalize(ground_truth).split())
    pred_tokens = set(normalize(prediction).split())
    if not gt_tokens:
        return 0
    overlap = gt_tokens & pred_tokens
    return int(len(overlap) / len(gt_tokens) >= 0.5)


def token_f1(prediction: str, ground_truth: str) -> float:
    """Compute token-level F1 score."""
    pred_tokens = normalize(prediction).split()
    gt_tokens = normalize(ground_truth).split()

    if not pred_tokens or not gt_tokens:
        return 0.0

    pred_set = set(pred_tokens)
    gt_set = set(gt_tokens)
    common = pred_set & gt_set

    if not common:
        return 0.0

    precision = len(common) / len(pred_set)
    recall = len(common) / len(gt_set)
    f1 = 2 * precision * recall / (precision + recall)
    return round(f1, 4)


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def run(config: dict):
    """Main function: compute evaluation metrics for all LLM answers."""
    outputs_path = Path(config["paths"]["outputs"])
    evaluation_path = Path(config["paths"]["evaluation"])
    evaluation_path.mkdir(parents=True, exist_ok=True)

    answers_file = outputs_path / "llm_answers.csv"
    if not answers_file.exists():
        logger.error(f"No LLM answers found at {answers_file}. Run run_llm_experiments.py first.")
        return

    rows = []
    with open(answers_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    results = []
    for row in rows:
        gt = row["ground_truth"]
        answer_a = row["llm_answer_a"]
        answer_b = row["llm_answer_b"]

        results.append({
            "task_id": row["task_id"],
            "category": row["category"],
            "question": row["question"],
            "ground_truth": gt,

            # Approach A metrics
            "a_exact_match": exact_match(answer_a, gt),
            "a_partial_match": partial_match(answer_a, gt),
            "a_f1": token_f1(answer_a, gt),
            "a_answer": answer_a,

            # Approach B metrics
            "b_exact_match": exact_match(answer_b, gt),
            "b_partial_match": partial_match(answer_b, gt),
            "b_f1": token_f1(answer_b, gt),
            "b_answer": answer_b,
        })

    # Save full results
    output_file = config["evaluation"]["output_file"]
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    # Print summary
    n = len(results)
    if n > 0:
        avg_a_em = sum(r["a_exact_match"] for r in results) / n
        avg_b_em = sum(r["b_exact_match"] for r in results) / n
        avg_a_f1 = sum(r["a_f1"] for r in results) / n
        avg_b_f1 = sum(r["b_f1"] for r in results) / n

        logger.success("=" * 50)
        logger.success(f"Evaluation Summary ({n} tasks)")
        logger.success(f"Approach A (LLM only) — Exact Match: {avg_a_em:.2%}, F1: {avg_a_f1:.4f}")
        logger.success(f"Approach B (Structured) — Exact Match: {avg_b_em:.2%}, F1: {avg_b_f1:.4f}")
        logger.success("=" * 50)

    logger.success(f"Full results saved to {output_file}")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
