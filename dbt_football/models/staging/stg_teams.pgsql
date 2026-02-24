{{ config(materialized='view') }}

WITH raw_teams AS (
    SELECT 
        league_id,
        season,
        jsonb_array_elements(data) as team_element
    FROM {{ source('raw_data', 'teams') }}
)

SELECT
    (team_element->'team'->>'id')::int AS team_id,
    league_id,
    season,
    team_element->'team'->>'name' AS team_name,
    team_element->'team'->>'code' AS team_code,
    team_element->'venue'->>'name' AS stadium_name,
    team_element->'venue'->>'city' AS city
FROM raw_teams