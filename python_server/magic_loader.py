
import requests
import json
import os
import time

MAGIC_DB_FILE = "data/db/magic_db.json"

def fetch_magic_cards():
    print("Fetching Magic cards from Scryfall API...")
    
    # Scryfall provides a huge bulk data file, but for our "popular" seed we can just search for a few popular sets or generic query.
    # Let's search for the top 100 cards sorted by EDHREC rank (popularity)
    api_url = "https://api.scryfall.com/cards/search"
    params = {
        "q": "f:commander", # legal in commander (broad)
        "order": "edhrec",
        "dir": "asc", # most popular first
        "page": 1
    }
    
    cards_found = []
    
    try:
        response = requests.get(api_url, params=params)
        if response.status_code == 200:
            data = response.json()
            cards = data.get('data', [])
            cards_found.extend(cards)
            print(f"  Got {len(cards)} cards (page 1)")
            
            # Maybe get page 2
            if data.get('has_more'):
                time.sleep(0.1) # Scryfall asks for 100ms delay between requests
                params['page'] = 2
                response = requests.get(api_url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    cards_found.extend(data.get('data', []))
                    print(f"  Got {len(data.get('data', []))} cards (page 2)")
    except Exception as e:
        print(f"Error fetching Magic cards: {e}")
        return

    # Process and Save
    magic_db = {}
    
    # Load existing if any?
    if os.path.exists(MAGIC_DB_FILE):
        try:
            with open(MAGIC_DB_FILE, 'r', encoding='utf-8') as f:
                magic_db = json.load(f)
        except:
            pass

    for card in cards_found:
        card_id = card.get('id')
        if card_id:
            # Handle double-faced cards (image_uris might be inside 'card_faces')
            image_url = ""
            if 'image_uris' in card:
                image_url = card['image_uris'].get('normal') or card['image_uris'].get('small')
            elif 'card_faces' in card and 'image_uris' in card['card_faces'][0]:
                image_url = card['card_faces'][0]['image_uris'].get('normal')

            magic_db[card_id] = {
                "id": card_id,
                "name": card.get('name'),
                "image_url": image_url,
                "set": card.get('set_name'),
                "rarity": card.get('rarity'),
                "cmc": card.get('cmc'),
                "type": card.get('type_line'),
                "oracle_text": card.get('oracle_text')
            }

    # Ensure directory exists
    os.makedirs(os.path.dirname(MAGIC_DB_FILE), exist_ok=True)

    with open(MAGIC_DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(magic_db, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(magic_db)} Magic cards to {MAGIC_DB_FILE}")

if __name__ == "__main__":
    fetch_magic_cards()
