import os
import requests
import psycopg2
from psycopg2.extras import Json
import time

# Configurare conexiune (Portul 5433 conform succesului anterior)
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": "5432",
    "database": "football_db",
    "user": "admin",
    "password": "adminpass"
}

API_KEY = "CHEIA_TA_AICI"
HEADERS = {
    'x-rapidapi-key': API_KEY,
    'x-rapidapi-host': 'v3.football.api-sports.io'
}

# CONFIGURARE LIGI ȘI SEZOANE (Adaugă aici ce vrei)
TARGETS = [
    {"league": 283, "seasons": [2023, 2024, 2025]}, # Liga 1
    {"league": 39, "seasons": [2024, 2025]},        # Premier League
]

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)

def run_ingestion():
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Creăm schema și tabelele dacă nu există
    cur.execute("CREATE SCHEMA IF NOT EXISTS raw;")
    for table in ['teams', 'fixtures', 'leagues_meta','statistics']:
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS raw.{table} (
                id SERIAL PRIMARY KEY,
                league_id INT,
                season INT,
                data JSONB,
                extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

    for target in TARGETS:
        l_id = target["league"]
        for season in target["seasons"]:
            print(f"\n--- Procesare Liga {l_id} | Sezon {season} ---")
            
            # 1. Endpoint TEAMS: Aduce toate echipele dintr-o ligă/sezon (1 APEL)
            # Conține: ID, Nume, Stadion, Capacitate, Oraș, Logo
            fetch_and_save(cur, "teams", {"league": l_id, "season": season}, l_id, season)

            # 2. Endpoint FIXTURES: Aduce TOATE meciurile sezonului (1 APEL)
            # Conține: Rezultate, Scor la pauză, Arbitri, Locație, Status
            fetch_and_save(cur, "fixtures", {"league": l_id, "season": season}, l_id, season)

            # 3. Endpoint LEAGUE: Informații extra despre ligă (1 APEL)
            fetch_and_save(cur, "leagues", {"id": l_id, "season": season}, l_id, season)

            # 4. Endpoint STATISTICS: Informații extra despre stst (1 APEL)
            fetch_and_save(cur, "fixtures/statistics", {"id": l_id, "season": season}, l_id, season)
            
            conn.commit()
            # Mică pauză pentru a nu bloca API-ul (rate limiting)
            time.sleep(1)

    cur.close()
    conn.close()
    print("\n[DONE] Toate datele au fost salvate în schema 'raw'.")

def fetch_and_save(cur, endpoint, params, l_id, season):
    url = f"https://v3.football.api-sports.io/{endpoint}"
    print(f"Apelăm {endpoint}...")
    response = requests.get(url, headers=HEADERS, params=params)
    
    if response.status_code == 200:
        data = response.json().get('response', [])
        if data:
            # Salvăm league_id și season separat pentru a fi ușor de filtrat în SQL/dbt
            table_name = "leagues_meta" if endpoint == "leagues" else endpoint
            cur.execute(
                f"INSERT INTO raw.{table_name} (league_id, season, data) VALUES (%s, %s, %s)",
                (l_id, season, Json(data))
            )
            print(f"  OK: {len(data)} înregistrări.")
        else:
            print(f"  Avertisment: Nu s-au întors date pentru {endpoint}.")
    else:
        print(f"  Eroare API {response.status_code}: {response.text}")

if __name__ == "__main__":
    run_ingestion()