"""
main.py — Pipeline Entry Point
================================
Run the full benchmark pipeline or individual steps.

Usage:
    python main.py                    # Run all steps
    python main.py --step prepare     # Run only data preparation
    python main.py --step database    # Run only DB creation
    python main.py --step groundtruth # Run only SQL ground truth generation
    python main.py --step llm         # Run only LLM experiments
    python main.py --step evaluate    # Run only evaluation
"""

import argparse
import yaml
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Load central config
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)


def run_step(step: str):
    """Run a single pipeline step by name."""

    if step == "prepare":
        logger.info("Step 1: Data Preparation")
        from src.data_preparation import run
        run(config)

    elif step == "synthetic":
        logger.info("Step 2: Synthetic Data Preparation (optional)")
        from src.synthetic_data_preparation import run
        run(config)

    elif step == "database":
        logger.info("Step 3: Create SQLite Database")
        from src.create_database import run
        run(config)

    elif step == "groundtruth":
        logger.info("Step 4: Generate SQL Ground Truth")
        from src.generate_sql_groundtruth import run
        run(config)

    elif step == "llm":
        logger.info("Step 5: Run LLM Experiments")
        from src.run_llm_experiments import run
        run(config)

    elif step == "evaluate":
        logger.info("Step 6: Evaluate Results")
        from src.evaluate_results import run
        run(config)

    else:
        logger.error(f"Unknown step: '{step}'. Choose from: prepare, synthetic, database, groundtruth, llm, evaluate")


def run_all():
    """Run the complete pipeline end to end."""
    logger.info("=" * 60)
    logger.info("Starting Full Benchmark Pipeline")
    logger.info("=" * 60)

    for step in ["prepare", "database", "groundtruth", "llm", "evaluate"]:
        run_step(step)

    logger.success("Pipeline complete! Check results/evaluation/ for results.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IMDb Benchmark Pipeline")
    parser.add_argument(
        "--step",
        type=str,
        default=None,
        help="Run a specific step: prepare | synthetic | database | groundtruth | llm | evaluate"
    )
    args = parser.parse_args()

    if args.step:
        run_step(args.step)
    else:
        run_all()
