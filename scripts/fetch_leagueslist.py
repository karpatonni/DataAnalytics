import requests
import json

# Configurare
API_KEY = '16ad6a793800732db03efa9f1b10adf5'
BASE_URL = "https://v3.football.api-sports.io/leagues"

headers = {
    'x-rapidapi-host': "v3.football.api-sports.io",
    'x-rapidapi-key': API_KEY
}

def fetch_leagues():
    try:
        print("Interoghez API-ul pentru lista de ligi...")
        response = requests.get(BASE_URL, headers=headers)
        response.raise_for_status() # Verifică dacă cererea a reușit
        
        data = response.json()
        
        # Salvăm datele local pentru a nu mai consuma apeluri
        with open('leagues_data.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
        print(f"Succes! Am găsit {len(data['response'])} ligi.")
        return data['response']

    except Exception as e:
        print(f"Eroare la interogare: {e}")
        return None

# Rulare
leagues = fetch_leagues()

# Exemplu: Cum cauți o ligă anume în datele primite (ex: Romania)
if leagues:
    print("\nLigi disponibile în România:")
    for item in leagues:
        if item['country']['name'] == 'Romania':
            league_id = item['league']['id']
            league_name = item['league']['name']
            seasons = [s['year'] for s in item['seasons']]
            print(f"ID: {league_id} | Nume: {league_name} | Sezoane: {seasons}")