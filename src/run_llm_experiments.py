"""
src/run_llm_experiments.py
============================
Step 5: Run LLM experiments.

Two approaches:
  A) LLM Only  — feed the raw data context + question directly
  B) Structured Detour — LLM generates SQL → execute on DB → LLM formats answer

For each task in results/sql_ground_truth/ground_truth.csv, this script:
1. Builds a prompt using the template from prompts/
2. Calls the LLM API (OpenAI or Anthropic)
3. Saves the LLM's raw answer to results/llm_outputs/gpt_5_3/
"""

import os
import csv
import json
import sqlite3
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv

load_dotenv()


# -------------------------------------------------------
# LLM API Callers
# -------------------------------------------------------

def call_openai(prompt: str, config: dict) -> str:
    """Call OpenAI API and return the model's text response."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model=config["llm"]["model"],
            messages=[{"role": "user", "content": prompt}],
            temperature=config["llm"]["temperature"],
            max_tokens=config["llm"]["max_tokens"]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return f"API_ERROR: {e}"


def call_anthropic(prompt: str, config: dict) -> str:
    """Call Anthropic API and return the model's text response."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        message = client.messages.create(
            model=config["llm"]["model"],
            max_tokens=config["llm"]["max_tokens"],
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text.strip()
    except Exception as e:
        logger.error(f"Anthropic API error: {e}")
        return f"API_ERROR: {e}"


def call_llm(prompt: str, config: dict) -> str:
    """Route to the correct LLM provider based on config."""
    provider = config["llm"]["provider"]
    if provider == "openai":
        return call_openai(prompt, config)
    elif provider == "anthropic":
        return call_anthropic(prompt, config)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


# -------------------------------------------------------
# Approach A: LLM Only
# -------------------------------------------------------

def load_prompt_template(prompts_path: Path, template_name: str) -> str:
    """Load a prompt template file."""
    template_file = prompts_path / template_name
    if template_file.exists():
        return template_file.read_text(encoding="utf-8")
    # Default fallback prompt
    return "Answer the following question based on the data provided:\n\nQuestion: {question}\n\nData:\n{data}"


def run_approach_a(task: dict, config: dict, prompts_path: Path) -> str:
    """Approach A: Feed raw data + question directly to LLM."""
    template = load_prompt_template(prompts_path, "prompt_approach_a.txt")
    prompt = template.format(
        question=task["question"],
        data="[Provide a relevant excerpt of the dataset here]"  # TODO: inject real data
    )
    return call_llm(prompt, config)


# -------------------------------------------------------
# Approach B: Structured Detour 
# -------------------------------------------------------

def run_approach_b(task: dict, config: dict, prompts_path: Path, conn: sqlite3.Connection) -> str:
    """
    Approach B: LLM generates SQL → execute on DB → LLM formats answer.
    Step B1: Ask LLM to write SQL
    Step B2: Execute SQL on SQLite
    Step B3: Ask LLM to format the result
    """
    # Step B1: Generate SQL
    sql_template = load_prompt_template(prompts_path, "prompt_approach_b_sql.txt")
    sql_prompt = sql_template.format(question=task["question"])
    generated_sql = call_llm(sql_prompt, config)

    # Clean up generated SQL (LLMs sometimes wrap in ```sql ... ```)
    generated_sql = generated_sql.strip()
    if generated_sql.startswith("```"):
        lines = generated_sql.split("\n")
        generated_sql = "\n".join(lines[1:-1])

    # Step B2: Execute generated SQL
    try:
        cursor = conn.cursor()
        cursor.execute(generated_sql)
        rows = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description] if cursor.description else []
        sql_result = str([dict(zip(col_names, row)) for row in rows[:20]])  # limit to 20 rows
    except sqlite3.Error as e:
        sql_result = f"SQL_EXECUTION_ERROR: {e}"

    # Step B3: Format result with LLM
    format_template = load_prompt_template(prompts_path, "prompt_approach_b_format.txt")
    format_prompt = format_template.format(
        question=task["question"],
        sql_result=sql_result
    )
    final_answer = call_llm(format_prompt, config)
    return final_answer


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def run(config: dict):
    """Main function: run both approaches on all tasks."""
    sql_ground_truth_path = Path(config["paths"]["sql_ground_truth"])
    outputs_path = Path(config["paths"]["outputs"])
    prompts_path = Path(config["paths"]["prompts"])
    db_path = Path(config["paths"]["database"])
    outputs_path.mkdir(parents=True, exist_ok=True)

    # Load ground truth tasks
    gt_file = sql_ground_truth_path / "ground_truth.csv"
    tasks = []
    with open(gt_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tasks.append(row)
    logger.info(f"Running experiments on {len(tasks)} tasks")

    conn = sqlite3.connect(db_path)
    results = []

    for task in tasks:
        task_id = task["task_id"]
        logger.info(f"Task {task_id}: {task['question'][:60]}...")

        answer_a = run_approach_a(task, config, prompts_path)
        answer_b = run_approach_b(task, config, prompts_path, conn)

        results.append({
            "task_id": task_id,
            "category": task["category"],
            "question": task["question"],
            "ground_truth": task["ground_truth"],
            "llm_answer_a": answer_a,
            "llm_answer_b": answer_b,
        })

    conn.close()

    # Save to outputs
    output_file = outputs_path / "llm_answers.csv"
    if results:
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)

    logger.success(f"LLM outputs saved to {output_file}")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
