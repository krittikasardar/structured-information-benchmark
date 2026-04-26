WITH genre_split AS (
    SELECT
        tconst,
        primaryTitle,
        averageRating,
        numVotes,
        TRIM(value) AS genre
    FROM movies
    JOIN json_each('["' || REPLACE(genres, ',', '","') || '"]') ON 1=1
),
ranked AS (
    SELECT
        tconst,
        primaryTitle,
        averageRating,
        genre,
        ROW_NUMBER() OVER (PARTITION BY genre ORDER BY averageRating DESC, numVotes DESC) AS genre_rank
    FROM genre_split
),
top3 AS (
    SELECT * FROM ranked WHERE genre_rank <= 3
),
multi_genre_top3 AS (
    SELECT tconst
    FROM top3
    GROUP BY tconst
    HAVING COUNT(DISTINCT genre) > 1
)
SELECT
    t.tconst,
    t.primaryTitle,
    t.genre,
    t.genre_rank,
    t.averageRating
FROM top3 t
WHERE t.tconst NOT IN (SELECT tconst FROM multi_genre_top3)
ORDER BY t.genre, t.genre_rank;
