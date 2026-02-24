import os
import requests
import psycopg2
from psycopg2.extras import Json
from datetime import datetime

# Credențiale (Verifică să fie cele care au mers la conexiunea VS Code)
DB_HOST = "127.0.0.1"
DB_PORT = "5432" 
DB_NAME = "football_db"
DB_USER = "admin"
DB_PASS = "adminpass"
API_KEY = "16ad6a793800732db03efa9f1b10adf5" # Pune cheia ta de la RapidAPI

LEAGUE_ID = 39
SEASON = 2024

def ingest_data(endpoint, table_name, params):
    url = f"https://v3.football.api-sports.io/{endpoint}"
    headers = {
        'x-rapidapi-key': API_KEY, 
        'x-rapidapi-host': 'v3.football.api-sports.io'
    }
    
    print(f"--- Ingestie {endpoint} pentru Premier League (Sezon {SEASON}) ---")
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code != 200:
        print(f"Eroare API: {response.status_code}")
        return

    data = response.json().get('response', [])
    
    if not data:
        print(f"Nu am găsit date pentru {endpoint}. Verifică dacă sezonul a început/există date.")
        return

    try:
        conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASS)
        cur = conn.cursor()
        
        cur.execute("CREATE SCHEMA IF NOT EXISTS premierleague;")
        
        # Folosim DROP TABLE pentru teste, dar în producție am face Incremental Load
        cur.execute(f"DROP TABLE IF EXISTS premierleague.{table_name};")
        cur.execute(f"""
            CREATE TABLE premierleague.{table_name} (
                id SERIAL PRIMARY KEY,
                data JSONB,
                extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Inserăm tot setul de date ca un singur obiect JSONB (o singură linie în tabel)
        # Este cea mai sigură metodă de Ingestie Bruntă (ELT)
        cur.execute(f"INSERT INTO premierleague.{table_name} (data) VALUES (%s)", [Json(data)])
        
        conn.commit()
        print(f"Succes! Am inserat {len(data)} elemente în premierleague.{table_name}")
        
    except Exception as e:
        print(f"Eroare la baza de date: {e}")
    finally:
        if conn:
            cur.close()
            conn.close()

if __name__ == "__main__":
    # Luăm echipele
    ingest_data("teams", "teams", {"league": LEAGUE_ID, "season": SEASON})
    # Luăm meciurile (fixtures)
    ingest_data("fixtures", "fixtures", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("players/profiles", "players", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("transfers", "transfers", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("odds", "odds", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("injuries", "injuries", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("standings", "standings", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("fixtures/statistics", "statistics", {"league": LEAGUE_ID, "season": SEASON})
    ingest_data("fixtures/events", "events", {"league": LEAGUE_ID, "season": SEASON})