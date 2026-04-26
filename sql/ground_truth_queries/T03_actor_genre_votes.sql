WITH cast_entries AS (
    -- Split Cast_and_Crew into individual "Name (role)" entries
    SELECT
        m.tconst,
        m.averageRating,
        m.numVotes,
        m.genres,
        TRIM(value) AS entry
    FROM movies m,
    json_each('["' || REPLACE(REPLACE(m.Cast_and_Crew, '"', '\"'), '), ', ')","') || '"]') AS j
),
actors AS (
    SELECT
        tconst,
        averageRating,
        numVotes,
        genres,
        TRIM(SUBSTR(entry, 1, INSTR(entry, ' (') - 1)) AS actor_name
    FROM cast_entries
    WHERE entry LIKE '%(actor)%' OR entry LIKE '%(actress)%'
),
actor_genres AS (
    SELECT
        a.actor_name,
        a.tconst,
        a.averageRating,
        a.numVotes,
        TRIM(g.value) AS genre
    FROM actors a,
    json_each('["' || REPLACE(a.genres, ',', '","') || '"]') AS g
),
actor_stats AS (
    SELECT
        actor_name,
        COUNT(DISTINCT genre)   AS distinct_genres,
        SUM(DISTINCT numVotes)  AS total_votes  -- DISTINCT to avoid double-counting per movie
    FROM actor_genres
    GROUP BY actor_name
    HAVING COUNT(DISTINCT genre) >= 3
       AND SUM(DISTINCT numVotes) > 50000
),
best_movie AS (
    SELECT
        a.actor_name,
        m.primaryTitle AS best_movie_title,
        m.averageRating AS best_rating,
        ROW_NUMBER() OVER (
            PARTITION BY a.actor_name
            ORDER BY m.averageRating DESC, m.numVotes DESC
        ) AS rn
    FROM actor_stats a
    JOIN actors act ON act.actor_name = a.actor_name
    JOIN movies m ON m.tconst = act.tconst
)
SELECT
    s.actor_name,
    s.distinct_genres,
    s.total_votes,
    b.best_movie_title,
    b.best_rating
FROM actor_stats s
JOIN best_movie b ON b.actor_name = s.actor_name AND b.rn = 1
ORDER BY s.total_votes DESC;
