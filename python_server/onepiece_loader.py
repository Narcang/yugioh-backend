import requests
import json
import os

ONEPIECE_DB_FILE = "data/db/onepiece_db.json"

def fetch_onepiece_cards():
    print("Fetching One Piece cards from optcgapi.com...")
    
    try:
        # Fetch all cards from the API
        response = requests.get("https://optcgapi.com/api/allSetCards/", timeout=30)
        if response.status_code == 200:
            cards = response.json()
            print(f"  Got {len(cards)} cards from API")
            
            # Process and save
            onepiece_db = {}
            
            for card in cards[:200]:  # Limit to first 200 for initial seed
                card_id = card.get('card_set_id', '')
                if card_id:
                    onepiece_db[card_id] = {
                        "id": card_id,
                        "name": card.get('card_name', 'Unknown'),
                        "image_url": card.get('card_image', ''),
                        "set": card.get('set_name', ''),
                        "rarity": card.get('rarity', ''),
                        "type": card.get('card_type', ''),
                        "text": card.get('card_text', ''),
                        "color": card.get('color', ''),
                        "cost": card.get('cost', ''),
                        "power": card.get('power', ''),
                        "counter": card.get('counter', '')
                    }
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(ONEPIECE_DB_FILE), exist_ok=True)
            
            with open(ONEPIECE_DB_FILE, 'w', encoding='utf-8') as f:
                json.dump(onepiece_db, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Saved {len(onepiece_db)} One Piece cards to {ONEPIECE_DB_FILE}")
        else:
            print(f"Error: HTTP {response.status_code}")
    except Exception as e:
        print(f"Error fetching One Piece cards: {e}")

if __name__ == "__main__":
    fetch_onepiece_cards()
