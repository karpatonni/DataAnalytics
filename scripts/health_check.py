import requests

API_KEY = '16ad6a793800732db03efa9f1b10adf5'
HEADERS = {
    'x-rapidapi-host': "v3.football.api-sports.io",
    'x-rapidapi-key': API_KEY
}

def check_endpoint_data(league_id, season):
    # Testăm endpoint-ul de fixtures pentru că e cel mai relevant
    url = f"https://v3.football.api-sports.io/fixtures?league={league_id}&season={season}"
    
    response = requests.get(url, headers=HEADERS)
    data = response.json()
    
    results_count = data.get('results', 0)
    
    if results_count > 0:
        print(f"✅ Succes! Liga {league_id}, Sezon {season} are {results_count} meciuri.")
        # Aici poți declanșa ingestia propriu-zisă
        return True
    else:
        print(f"❌ Gol! Liga {league_id}, Sezon {season} returnează 0 rezultate.")
        return False

# Exemplu de testare rapidă
# 39 = Premier League, 2023 = Sezon
check_endpoint_data(39, 2025)
check_endpoint_data(39, 2025)
