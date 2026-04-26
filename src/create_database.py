"""
src/create_database.py
========================
Step 3: Load processed CSV files into a SQLite database.

Tables created:
- titles       (tconst, primaryTitle, titleType, startYear, genres, runtimeMinutes, averageRating, numVotes)
- names        (nconst, primaryName, birthYear, primaryProfession)
- crew         (tconst, directors, writers)

Why SQLite?
- Zero setup, file-based, works on all platforms
- Supports full SQL (JOINs, GROUP BY, subqueries)
- Python has built-in sqlite3 support
"""

import sqlite3
import pandas as pd
from pathlib import Path
from loguru import logger


def create_titles_table(conn: sqlite3.Connection, processed_path: Path):
    """Load titles_rated.csv into the 'titles' table."""
    filepath = processed_path / "titles_rated.csv"
    logger.info(f"Loading {filepath} into 'titles' table")

    df = pd.read_csv(filepath, dtype=str)

    # Convert numeric columns
    for col in ["startYear", "numVotes", "runtimeMinutes"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "averageRating" in df.columns:
        df["averageRating"] = pd.to_numeric(df["averageRating"], errors="coerce")

    df.to_sql("titles", conn, if_exists="replace", index=False)
    logger.info(f"Inserted {len(df):,} rows into 'titles'")


def create_names_table(conn: sqlite3.Connection, processed_path: Path):
    """Load names.csv into the 'names' table."""
    filepath = processed_path / "names.csv"
    logger.info(f"Loading {filepath} into 'names' table")

    df = pd.read_csv(filepath, dtype=str)
    df.to_sql("names", conn, if_exists="replace", index=False)
    logger.info(f"Inserted {len(df):,} rows into 'names'")


def create_crew_table(conn: sqlite3.Connection, processed_path: Path):
    """Load crew.csv into the 'crew' table."""
    filepath = processed_path / "crew.csv"
    logger.info(f"Loading {filepath} into 'crew' table")

    df = pd.read_csv(filepath, dtype=str)
    df.to_sql("crew", conn, if_exists="replace", index=False)
    logger.info(f"Inserted {len(df):,} rows into 'crew'")


def add_indexes(conn: sqlite3.Connection):
    """Add indexes to speed up common queries."""
    logger.info("Adding indexes...")
    cursor = conn.cursor()
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_titles_year ON titles(startYear)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_titles_rating ON titles(averageRating)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_titles_type ON titles(titleType)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_crew_tconst ON crew(tconst)")
    conn.commit()
    logger.info("Indexes created.")


def run(config: dict):
    """Main function: build the SQLite database."""
    processed_path = Path(config["paths"]["processed_data"])
    db_path = Path(config["paths"]["database"])
    db_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info(f"Creating database at {db_path}")
    conn = sqlite3.connect(db_path)

    create_titles_table(conn, processed_path)
    create_names_table(conn, processed_path)
    create_crew_table(conn, processed_path)
    add_indexes(conn)

    conn.close()
    logger.success(f"Database ready: {db_path}")


if __name__ == "__main__":
    import yaml
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    run(config)
