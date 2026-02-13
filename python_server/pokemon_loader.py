import os
import requests
import json

POKEMON_API = "https://api.pokemontcg.io/v2/cards"
POKEMON_DB_FILE = "data/db/pokemon_db.json"
API_KEY = "b8c54c7d-be4f-437b-9784-da79bb48da9d"  # Your API key

def download_pokemon_cards():
    """Download popular Pokemon cards and save to JSON database"""
    print("Fetching Pokemon cards from API...")
    
    headers = {"X-Api-Key": API_KEY}
    all_cards = []
    
    # Fetch multiple pages to get more cards
    for page in range(1, 6):  # Get 5 pages = ~500 cards
        try:
            print(f"Fetching page {page}...")
            response = requests.get(
                f"{POKEMON_API}?page={page}&pageSize=100",
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                cards = data.get('data', [])
                all_cards.extend(cards)
                print(f"  Got {len(cards)} cards (total: {len(all_cards)})")
            else:
                print(f"  Error: Status {response.status_code}")
                break
                
        except Exception as e:
            print(f"  Error fetching page {page}: {e}")
            break
    
    print(f"\nProcessing {len(all_cards)} Pokemon cards...")
    
    # Create simplified database
    pokemon_db = {}
    for card in all_cards:
        card_id = card.get('id')
        if not card_id:
            continue
            
        pokemon_db[card_id] = {
            'id': card_id,
            'name': card.get('name', 'Unknown'),
            'image_url': card.get('images', {}).get('large') or card.get('images', {}).get('small', ''),
            'set': card.get('set', {}).get('name', 'Unknown'),
            'number': card.get('number', ''),
            'types': card.get('types', []),
            'supertype': card.get('supertype', '')
        }
    
    # Save to JSON file
    os.makedirs(os.path.dirname(POKEMON_DB_FILE), exist_ok=True)
    
    with open(POKEMON_DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(pokemon_db, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(pokemon_db)} Pokemon cards to {POKEMON_DB_FILE}")
    return len(pokemon_db)

if __name__ == "__main__":
    download_pokemon_cards()
