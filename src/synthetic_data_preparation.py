"""
src/synthetic_data_preparation.py
====================================
Step 2 (Optional): Generate synthetic IMDb-style data for controlled experiments.

Why synthetic data?
- Lets you create edge cases (e.g., exactly 1000 movies in a genre)
- Gives full control over ground truth
- Useful for stress-testing LLM limits

What this script does:
- Generates a synthetic movies/persons/ratings table
- Saves to data/synthetic/
"""

import random
import csv
from pathlib import Path
from loguru import logger

# Seed for reproducibility
random.seed(42)

GENRES = ["Action", "Comedy", "Drama", "Thriller", "Horror", "Romance", "Sci-Fi", "Animation", "Documentary"]
TITLE_TYPES = ["movie", "tvSeries"]

FIRST_NAMES = ["Alice", "Bob", "Carlos", "Diana", "Ethan", "Fiona", "George", "Hannah", "Ivan", "Julia"]
LAST_NAMES = ["Smith", "Johnson", "Müller", "Garcia", "Chen", "Kim", "Patel", "Brown", "Wilson", "Nguyen"]


def random_name() -> str:
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def generate_titles(n: int = 500) -> list[dict]:
    """Generate n synthetic movie/TV records."""
    records = []
    for i in range(1, n + 1):
        tconst = f"tt{i:07d}"
        title_type = random.choice(TITLE_TYPES)
        genre_count = random.randint(1, 3)
        genres = ",".join(random.sample(GENRES, genre_count))
        year = random.randint(1990, 2024)
        runtime = random.randint(60, 240)
        rating = round(random.uniform(1.0, 10.0), 1)
        votes = random.randint(500, 500000)

        records.append({
            "tconst": tconst,
            "titleType": title_type,
            "primaryTitle": f"Synthetic Title {i}",
            "startYear": year,
            "runtimeMinutes": runtime,
            "genres": genres,
            "averageRating": rating,
            "numVotes": votes,
        })
    return records


def generate_persons(n: int = 200) -> list[dict]:
    """Generate n synthetic person records."""
    records = []
    for i in range(1, n + 1):
        nconst = f"nm{i:07d}"
        records.append({
            "nconst": nconst,
            "primaryName": random_name(),
            "birthYear": random.randint(1940, 1990),
            "primaryProfession": random.choice(["director", "actor", "actress", "writer", "producer"]),
        })
    return records


def save_csv(records: list[dict], filepath: Path):
    """Save a list of dicts to CSV."""
    if not records:
        return
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    logger.info(f"Saved {len(records)} records to {filepath}")


def run(config: dict):
    """Main function: generate and save synthetic data."""
    synthetic_path = Path(config["paths"]["synthetic_data"])
    synthetic_path.mkdir(parents=True, exist_ok=True)

    titles = generate_titles(n=500)
    persons = generate_persons(n=200)

    save_csv(titles, synthetic_path / "synthetic_titles.csv")
    save_csv(persons, synthetic_path / "synthetic_persons.csv")

    # Small sample for Git
    save_csv(titles[:20], synthetic_path / "sample_synthetic_titles.csv")

    logger.success("Synthetic data generation complete.")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
