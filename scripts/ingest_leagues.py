import os
import requests
import json
import psycopg2
from psycopg2.extras import Json

# În interiorul Docker, folosim numele serviciului 'postgres'
# Dacă rulezi scriptul manual de pe host, folosești 'localhost'
DB_HOST = os.getenv('PG_HOST', 'localhost') 
DB_NAME = os.getenv('PG_DB', 'football_db')
DB_USER = os.getenv('PG_USER', 'admin')
DB_PASS = os.getenv('PG_PASS', 'adminpass')
API_KEY = os.getenv('FOOTBALL_API_KEY')

def run_leagues_ingestion():
    url = "https://v3.football.api-sports.io/leagues"
    headers = {'x-rapidapi-key': API_KEY, 'x-rapidapi-host': 'v3.football.api-sports.io'}
    
    print("Fetching data from API...")
    response = requests.get(url, headers=headers)
    data = response.json()['response']
    
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    cur = conn.cursor()
    
    # Creăm tabelul de RAW dacă nu există
    cur.execute("CREATE SCHEMA IF NOT EXISTS raw;")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS raw.leagues (
            id SERIAL PRIMARY KEY,
            data JSONB,
            extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Inserăm tot JSON-ul ca o singură intrare (Best practice pentru Ingestion Layer)
    # Ulterior, dbt va parsa acest JSON
    cur.execute("INSERT INTO raw.leagues (data) VALUES (%s)", [Json(data)])
    
    conn.commit()
    cur.close()
    conn.close()
    print("Ingestion complete!")

if __name__ == "__main__":
    run_leagues_ingestion()