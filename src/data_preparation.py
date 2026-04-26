"""
src/data_preparation.py
========================
Step 1: Load raw IMDb TSV files, clean them, and save a filtered subset.

What this script does:
- Reads IMDb TSV files from data/raw/
- Filters by year, minimum votes, and title type (movie/tvSeries)
- Merges ratings into the title table
- Saves a clean subset to data/processed/
"""

import pandas as pd
from pathlib import Path
from loguru import logger


def load_title_basics(raw_path: Path, config: dict) -> pd.DataFrame:
    """Load and filter title.basics.tsv"""
    filepath = raw_path / config["imdb_files"]["title_basics"]
    logger.info(f"Loading title basics from {filepath}")

    df = pd.read_csv(
        filepath,
        sep="\t",
        na_values=["\\N"],
        low_memory=False,
        dtype=str
    )

    # Filter by title type
    allowed_types = config["filters"]["title_types"]
    df = df[df["titleType"].isin(allowed_types)]

    # Filter by year
    df["startYear"] = pd.to_numeric(df["startYear"], errors="coerce")
    df = df[df["startYear"] >= config["filters"]["min_year"]]

    logger.info(f"Titles after filtering: {len(df):,}")
    return df


def load_title_ratings(raw_path: Path, config: dict) -> pd.DataFrame:
    """Load title.ratings.tsv"""
    filepath = raw_path / config["imdb_files"]["title_ratings"]
    logger.info(f"Loading ratings from {filepath}")

    df = pd.read_csv(filepath, sep="\t", na_values=["\\N"], dtype=str)
    df["numVotes"] = pd.to_numeric(df["numVotes"], errors="coerce")
    df["averageRating"] = pd.to_numeric(df["averageRating"], errors="coerce")

    # Filter by minimum votes
    df = df[df["numVotes"] >= config["filters"]["min_votes"]]
    logger.info(f"Ratings after vote filter: {len(df):,}")
    return df


def load_name_basics(raw_path: Path, config: dict) -> pd.DataFrame:
    """Load name.basics.tsv (persons/directors/actors)"""
    filepath = raw_path / config["imdb_files"]["name_basics"]
    logger.info(f"Loading name basics from {filepath}")
    df = pd.read_csv(filepath, sep="\t", na_values=["\\N"], dtype=str)
    return df


def load_title_crew(raw_path: Path, config: dict) -> pd.DataFrame:
    """Load title.crew.tsv (director/writer info per title)"""
    filepath = raw_path / config["imdb_files"]["title_crew"]
    logger.info(f"Loading title crew from {filepath}")
    df = pd.read_csv(filepath, sep="\t", na_values=["\\N"], dtype=str)
    return df


def run(config: dict):
    """Main function: clean and save processed IMDb data."""
    raw_path = Path(config["paths"]["raw_data"])
    processed_path = Path(config["paths"]["processed_data"])
    processed_path.mkdir(parents=True, exist_ok=True)

    # Load each table
    titles = load_title_basics(raw_path, config)
    ratings = load_title_ratings(raw_path, config)
    names = load_name_basics(raw_path, config)
    crew = load_title_crew(raw_path, config)

    # Merge ratings into titles (inner join = only titles with enough votes)
    titles_rated = titles.merge(ratings, on="tconst", how="inner")
    logger.info(f"Titles with sufficient ratings: {len(titles_rated):,}")

    # Save to processed/
    titles_rated.to_csv(processed_path / "titles_rated.csv", index=False)
    names.to_csv(processed_path / "names.csv", index=False)
    crew.to_csv(processed_path / "crew.csv", index=False)

    # Save a small sample for Git (first 100 rows)
    titles_rated.head(100).to_csv(processed_path / "sample_titles_rated.csv", index=False)

    logger.success("Data preparation complete.")
    logger.info(f"Files saved to {processed_path}")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
