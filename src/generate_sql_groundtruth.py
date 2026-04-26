"""
src/generate_sql_groundtruth.py
================================
Step 4: Load benchmark tasks and execute SQL queries to produce ground truth answers.

Each benchmark task (from data/benchmark_tasks/) has:
- id: unique identifier
- question: natural language question (used as LLM prompt)
- sql: the correct SQL query
- category: task category (aggregation, multi_hop, etc.)

This script:
1. Reads all task JSON files
2. Executes each SQL query on the SQLite database
3. Saves the result as the "ground truth answer"
4. Outputs a CSV to results/sql_ground_truth/ with: task_id, question, sql, ground_truth
"""

import sqlite3
import json
import csv
from pathlib import Path
from loguru import logger


def load_tasks(tasks_path: Path) -> list[dict]:
    """Load all .json task files from the tasks directory."""
    tasks = []
    for task_file in sorted(tasks_path.glob("*.json")):
        with open(task_file) as f:
            task = json.load(f)
        tasks.append(task)
    logger.info(f"Loaded {len(tasks)} tasks from {tasks_path}")
    return tasks


def execute_sql(conn: sqlite3.Connection, sql: str) -> str:
    """
    Execute a SQL query and return the result as a plain string.
    Returns an error message string if the query fails.
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description] if cursor.description else []

        if not rows:
            return "No results found."

        # Format as a simple readable string
        lines = [", ".join(col_names)]
        for row in rows:
            lines.append(", ".join(str(v) if v is not None else "NULL" for v in row))
        return "\n".join(lines)

    except sqlite3.Error as e:
        logger.warning(f"SQL error: {e}")
        return f"SQL_ERROR: {e}"


def run(config: dict):
    """Main function: generate ground truth answers for all tasks."""
    db_path = Path(config["paths"]["database"])
    tasks_path = Path(config["paths"]["tasks"])
    sql_ground_truth_path = Path(config["paths"]["sql_ground_truth"])
    sql_ground_truth_path.mkdir(parents=True, exist_ok=True)

    logger.info(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)

    tasks = load_tasks(tasks_path)
    results = []

    for task in tasks:
        task_id = task.get("id", "unknown")
        question = task.get("question", "")
        sql = task.get("sql", "")
        category = task.get("category", "unknown")

        logger.info(f"Processing task {task_id}: {question[:60]}...")
        ground_truth = execute_sql(conn, sql)

        results.append({
            "task_id": task_id,
            "category": category,
            "question": question,
            "sql": sql,
            "ground_truth": ground_truth
        })

    conn.close()

    # Save ground truth CSV
    output_file = sql_ground_truth_path / "ground_truth.csv"
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["task_id", "category", "question", "sql", "ground_truth"])
        writer.writeheader()
        writer.writerows(results)

    logger.success(f"Ground truth saved to {output_file}")
    logger.info(f"Total tasks processed: {len(results)}")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
