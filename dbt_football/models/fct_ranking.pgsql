{{ config(materialized='table') }}

WITH all_teams_points AS (
    -- Punctele obținute acasă
    SELECT 
        home_team_name AS team_name,
        points_home AS points,
        goals_home AS goals_scored,
        goals_away AS goals_conceded
    FROM {{ ref('stg_fixtures') }}
    
    UNION ALL
    
    -- Punctele obținute în deplasare
    SELECT 
        away_team_name AS team_name,
        points_away AS points,
        goals_away AS goals_scored,
        goals_home AS goals_conceded
    FROM {{ ref('stg_fixtures') }}
)

SELECT
    team_name,
    COUNT(*) AS matches_played,
    SUM(points) AS total_points,
    SUM(goals_scored) AS goals_scored,
    SUM(goals_conceded) AS goals_conceded,
    SUM(goals_scored) - SUM(goals_conceded) AS goal_difference
FROM all_teams_points
GROUP BY 1
ORDER BY total_points DESC, goal_difference DESC