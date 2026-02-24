-- 1. Verificăm dacă tabelele au fost create în schema raw
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'raw';

-- 2. Vedem echipele din Liga 1 (Extragem din JSONB)
-- Folosim jsonb_array_elements pentru că am salvat tot array-ul într-o celulă
SELECT 
    elem->'team'->>'name' AS echipa,
    elem->'venue'->>'city' AS oras,
    elem->'team'->>'founded' AS an_infiintare
FROM raw.teams, 
     jsonb_array_elements(data) AS elem;

-- 3. Verificăm ultimele meciuri jucate sau programate
SELECT 
    elem->'fixture'->>'date' AS data_meci,
    elem->'teams'->'home'->>'name' AS gazde,
    elem->'teams'->'away'->>'name' AS oaspeti,
    elem->'goals'->>'home' AS goluri_gazde,
    elem->'goals'->>'away' AS goluri_oaspeti
FROM raw.fixtures, 
     jsonb_array_elements(data) AS elem
ORDER BY data_meci DESC
LIMIT 10;


select * from raw.fixtures;
select * from premierleague.injuries;
select * from staging.stg_injuries
    where team_name='Liverpool';
select injury_type,count(1) as occurence 
    from staging.stg_injuries
    group by injury_type
    order by 2 desc;