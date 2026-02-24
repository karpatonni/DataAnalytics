{{ config(materialized='view') }}

WITH base_fixtures AS (
    SELECT 
        league_id,
        season,
        jsonb_array_elements(data) as f
    FROM {{ source('raw_data', 'fixtures') }}
)

SELECT
    (f->'fixture'->>'id')::int AS fixture_id,
    (f->'fixture'->>'date')::timestamp AS match_date,
    f->'fixture'->'venue'->>'name' AS stadium,
    (f->'teams'->'home'->>'id')::int AS home_team_id,
    f->'teams'->'home'->>'name' AS home_team_name,
    (f->'teams'->'away'->>'id')::int AS away_team_id,
    f->'teams'->'away'->>'name' AS away_team_name,
    (f->'goals'->>'home')::int AS goals_home,
    (f->'goals'->>'away')::int AS goals_away,
    -- Logica de puncte (Senior SQL style)
    CASE 
        WHEN (f->'goals'->>'home')::int > (f->'goals'->>'away')::int THEN 3
        WHEN (f->'goals'->>'home')::int = (f->'goals'->>'away')::int THEN 1
        ELSE 0 
    END AS points_home,
    CASE 
        WHEN (f->'goals'->>'away')::int > (f->'goals'->>'home')::int THEN 3
        WHEN (f->'goals'->>'away')::int = (f->'goals'->>'home')::int THEN 1
        ELSE 0 
    END AS points_away
FROM base_fixtures
WHERE f->'fixture'->'status'->>'short' = 'FT' -- Doar meciuri terminate