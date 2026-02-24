{{ config(materialized='view') }}

WITH flattened_injuries AS (
    SELECT
        -- Folosim jsonb_array_elements dacă 'data' este un array de accidentări
        jsonb_array_elements(data) as injury_record
    FROM {{ source('raw_api', 'injuries') }}
)

SELECT
    -- Extragem ID-ul ligii din interiorul JSON-ului (verifică structura API-ului)
    -- De obicei în injuries API-Football, league_id nu e direct în obiectul de injury, 
    -- dar dacă l-ai pus în script, îl extragem așa:
    (injury_record->'player'->>'id')::int AS player_id,
    injury_record->'player'->>'name' AS player_name,
    injury_record->'team'->>'name' AS team_name,
    injury_record->'player'->>'reason' AS injury_type
FROM flattened_injuries