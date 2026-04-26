WITH year_avg AS (
    SELECT
        startYear,
        AVG(averageRating) AS yr_mean_rating
    FROM movies
    WHERE runtimeMinutes IS NOT NULL
      AND runtimeMinutes != ''
    GROUP BY startYear
),
above_avg_movies AS (
    SELECT
        m.tconst,
        m.startYear,
        CAST(m.runtimeMinutes AS INTEGER) AS runtime
    FROM movies m
    JOIN year_avg ya ON m.startYear = ya.startYear
    WHERE m.averageRating > ya.yr_mean_rating
      AND m.runtimeMinutes IS NOT NULL
      AND m.runtimeMinutes != ''
),
year_counts AS (
    SELECT startYear, COUNT(*) AS cnt
    FROM above_avg_movies
    GROUP BY startYear
    HAVING COUNT(*) >= 10
),
ordered AS (
    SELECT
        a.startYear,
        a.runtime,
        ROW_NUMBER() OVER (PARTITION BY a.startYear ORDER BY a.runtime) AS rn,
        COUNT(*) OVER (PARTITION BY a.startYear) AS total
    FROM above_avg_movies a
    JOIN year_counts yc ON a.startYear = yc.startYear
),
median_calc AS (
    SELECT
        startYear,
        AVG(runtime) AS median_runtime
    FROM ordered
    WHERE rn IN (
        (total + 1) / 2,
        (total + 2) / 2
    )
    GROUP BY startYear
)
SELECT
    startYear,
    ROUND(median_runtime, 1) AS median_runtime_above_avg_movies
FROM median_calc
ORDER BY median_runtime DESC;
