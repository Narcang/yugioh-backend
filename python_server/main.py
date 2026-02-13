from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import pickle
import os
from downloader import compute_phash, download_and_hash
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "data/db/phash_db.pkl"
POKEMON_DB_FILE = "data/db/pokemon_db.json"
MAGIC_DB_FILE = "data/db/magic_db.json"
ONEPIECE_DB_FILE = "data/db/onepiece_db.json"
db = {}
pokemon_db = {}
magic_db = {}
onepiece_db = {}

# Load DB on startup
@app.on_event("startup")
async def startup_event():
    global db, pokemon_db, magic_db, onepiece_db
    
    # Load Yu-Gi-Oh database
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'rb') as f:
            db = pickle.load(f)
        print(f"Loaded {len(db)} Yu-Gi-Oh cards into memory.")
    else:
        print("Yu-Gi-Oh DB not found. Please run /update_db")
    
    # Load Pokemon database
    if os.path.exists(POKEMON_DB_FILE):
        with open(POKEMON_DB_FILE, 'r', encoding='utf-8') as f:
            pokemon_db = json.load(f)
        print(f"Loaded {len(pokemon_db)} Pokemon cards into memory.")
    else:
        print("Pokemon DB not found. Run: python pokemon_loader.py")

    # Load Magic database
    if os.path.exists(MAGIC_DB_FILE):
        try:
            with open(MAGIC_DB_FILE, 'r', encoding='utf-8') as f:
                magic_db = json.load(f)
            print(f"Loaded {len(magic_db)} Magic cards into memory.")
        except Exception as e:
            print(f"Error loading Magic DB: {e}")
    else:
        print("Magic DB not found. Run: python magic_loader.py")

    # Load One Piece database
    if os.path.exists(ONEPIECE_DB_FILE):
        try:
            with open(ONEPIECE_DB_FILE, 'r', encoding='utf-8') as f:
                onepiece_db = json.load(f)
            print(f"Loaded {len(onepiece_db)} One Piece cards into memory.")
        except Exception as e:
            print(f"Error loading One Piece DB: {e}")
    else:
        print("One Piece DB not found. Run: python onepiece_loader.py")

@app.post("/update_db")
async def update_database():
    download_and_hash()
    with open(DB_FILE, 'rb') as f:
        global db
        db = pickle.load(f)
    return {"status": "updated", "count": len(db)}

@app.post("/identify")
async def identify_card(file: UploadFile = File(...)):
    if not db:
        return {"error": "Database not loaded"}

    # Read uploaded image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Compute hash of uploaded frame
    # NOTE: In a real scenario, we might want to detect the card box first.
    # For now, we assume the user centers the card artwork.
    target_hash = compute_phash_direct(img)
    
    if target_hash is None:
        return {"error": "Could not process image"}
        
    # Linear Search (Fast enough for <10k items in numpy)
    best_score = 0
    best_match = None
    
    # Flatten target for comparison
    target_flat = target_hash.flatten()
    
    # We can optimize this using vectorization if needed
    for cid, data in db.items():
        # Hamming distance: count differing bits
        db_flat = data['hash'].flatten()
        
        # XOR to find differences, then sum
        diff = np.count_nonzero(target_flat != db_flat)
        
        # pHash similarity: Lower diff is better. 
        # Threshold: usually < 10-15 bits difference for 64-bit hash
        if diff < 12: # Strict threshold
             # Found a potential match. Since we want the BEST match, we track min diff
             pass
             
    # Optimized Search
    # TODO: Vectorize this for production
    min_dist = 100
    best_card = None
    
    for cid, data in db.items():
        dist = np.count_nonzero(target_flat != data['hash'].flatten())
        if dist < min_dist:
            min_dist = dist
            best_card = data['name']
            
    if min_dist < 15: # Threshold for "Good Match"
        return {"match": True, "card": best_card, "distance": int(min_dist)}
    
    return {"match": False, "distance": int(min_dist)}

@app.get("/search")
async def search_card(q: str):
    if not db:
        return {"error": "Database not loaded"}
    
    q = q.lower()
    results = []
    
    # Fast linear search
    count = 0
    for cid, data in db.items():
        # Check English Name
        match = False
        if data.get('name_en') and q in data['name_en'].lower():
            match = True
        # Check Italian Name
        elif data.get('name_it') and q in data['name_it'].lower():
            match = True
            
        if match:
            # Prefer Italian name if available/matched, or standard English
            display_name = data.get('name_it') if data.get('name_it') else data['name_en']
            
            # Get image URL from ID using standard YGOPRODeck CDN
            img_url = f"https://images.ygoprodeck.com/images/cards_cropped/{cid}.jpg"
            
            results.append({
                "id": cid,
                "name": display_name,
                "image_url": img_url
            })
            count += 1
            if count >= 20: # Limit results
                break
                
    return {"results": results}


# ---------------------------------------------------------
# POKEMON LOGIC
# ---------------------------------------------------------

POKEMON_API_URL = "https://api.pokemontcg.io/v2/cards"
# API Key from pokemon_loader.py (or env var in production)
POKEMON_API_KEY = "b8c54c7d-be4f-437b-9784-da79bb48da9d"

searched_queries = set()

def save_pokemon_db():
    """Save the current in-memory pokemon_db to the JSON file"""
    try:
        with open(POKEMON_DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(pokemon_db, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(pokemon_db)} Pokemon cards to DB.")
    except Exception as e:
        print(f"Error saving Pokemon DB: {e}")

def save_magic_db():
    """Save the current in-memory magic_db to the JSON file"""
    try:
        with open(MAGIC_DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(magic_db, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(magic_db)} Magic cards to DB.")
    except Exception as e:
        print(f"Error saving Magic DB: {e}")

@app.get("/pokemon/search")
async def search_pokemon_card(q: str):
    """
    Search Pokemon cards by name.
    1. Local Search (Fast)
    2. External API Fallback (if few results)
    3. Cache new results locally
    """
    if pokemon_db is None:
        return {"error": "Pokemon database not loaded"}
    
    q_lower = q.lower()
    results = []
    
    # 1. Local Search
    # -----------------------------------------------------
    for card_id, data in pokemon_db.items():
        if q_lower in data['name'].lower():
            results.append({
                "id": data['id'],
                "name": data['name'],
                "image_url": data['image_url'],
                "set": data.get('set', 'Unknown'),
                "number": data.get('number', '')
            })
            
    print(f"[Pokemon] Local search for '{q}': found {len(results)} matches.")

    # 2. External Fallback (if logical)
    # -----------------------------------------------------
    # If we have very few results matching the exact query, try the API
    # 2. External Fallback (if logical)
    # -----------------------------------------------------
    # If we have very few results matching the exact query, try the API
    if len(results) < 5 and q_lower not in searched_queries:
        # Mark as searched to prevent spamming API for same term
        searched_queries.add(q_lower)
        print(f"[Pokemon] Fetching from external API for '{q}'...")
        try:
            headers = {"X-Api-Key": POKEMON_API_KEY}
            # Search loosely for name containing q
            api_query = f'name:"*{q}*"'
            resp = requests.get(
                f"{POKEMON_API_URL}",
                params={"q": api_query, "pageSize": 10},
                headers=headers,
                timeout=5
            )

            if resp.status_code == 200:
                data = resp.json()
                external_cards = data.get('data', [])
                
                new_cards_added = False
                
                for card in external_cards:
                    card_id = card.get('id')
                    
                    # If this card is NOT in our DB, add it
                    if card_id and card_id not in pokemon_db:
                        # Normalize data
                        new_entry = {
                            'id': card_id,
                            'name': card.get('name', 'Unknown'),
                            'image_url': card.get('images', {}).get('large') or card.get('images', {}).get('small', ''),
                            'set': card.get('set', {}).get('name', 'Unknown'),
                            'number': card.get('number', ''),
                            'types': card.get('types', []),
                            'supertype': card.get('supertype', '')
                        }
                        
                        # Add to memory
                        pokemon_db[card_id] = new_entry
                        new_cards_added = True
                        
                        # Add to current results list if not already present
                        # (Check optimization: avoid duplicates if local search found it but logic says it shouldn't have)
                        if not any(r['id'] == card_id for r in results):
                            results.append({
                                "id": new_entry['id'],
                                "name": new_entry['name'],
                                "image_url": new_entry['image_url'],
                                "set": new_entry['set'],
                                "number": new_entry['number']
                            })
                            
                if new_cards_added:
                    print(f"[Pokemon] Cached {len(external_cards)} new cards from API.")
                    # Persist to disk
                    save_pokemon_db()
            else:
                print(f"[Pokemon] API Error: {resp.status_code}")
                
        except Exception as e:
            print(f"[Pokemon] External search failed: {e}")

    # Limit final results
    return {"results": results[:20]}


# ---------------------------------------------------------
# MAGIC LOGIC
# ---------------------------------------------------------

magic_searched_queries = set()

@app.get("/magic/search")
async def search_magic_card(q: str):
    """
    Search Magic cards via Scryfall.
    1. Local Search
    2. Scryfall API Fallback
    3. Cache new results
    """
    if magic_db is None:
        return {"error": "Magic database not loaded"}

    q_lower = q.lower()
    results = []

    # 1. Local Search
    # -----------------------------------------------------
    for card_id, data in magic_db.items():
        if q_lower in data['name'].lower():
             results.append({
                "id": data['id'],
                "name": data['name'],
                "image_url": data['image_url'],
                "set": data.get('set', ''),
                "rarity": data.get('rarity', ''),
                "type": data.get('type', ''),
                "oracle_text": data.get('oracle_text', '')
            })

    print(f"[Magic] Local search for '{q}': found {len(results)} matches.")

    # 2. External Fallback
    # -----------------------------------------------------
    if len(results) < 5 and q_lower not in magic_searched_queries:
        magic_searched_queries.add(q_lower)
        print(f"[Magic] Fetching from Scryfall for '{q}'...")
        
        try:
            # Scryfall Fuzzy Search
            resp = requests.get(
                "https://api.scryfall.com/cards/search",
                params={"q": q},
                timeout=5
            )
            
            if resp.status_code == 200:
                data = resp.json()
                external_cards = data.get('data', [])
                new_cards_added = False
                
                for card in external_cards:
                    card_id = card.get('id')
                    
                    if card_id and card_id not in magic_db:
                        # Handle Images
                        image_url = ""
                        if 'image_uris' in card:
                             image_url = card['image_uris'].get('normal') or card['image_uris'].get('small')
                        elif 'card_faces' in card and 'image_uris' in card['card_faces'][0]:
                             image_url = card['card_faces'][0]['image_uris'].get('normal')
                        
                        new_entry = {
                            "id": card_id,
                            "name": card.get('name'),
                            "image_url": image_url,
                            "set": card.get('set_name'),
                            "rarity": card.get('rarity'),
                            "cmc": card.get('cmc'),
                            "type": card.get('type_line'),
                            "oracle_text": card.get('oracle_text')
                        }
                        
                        magic_db[card_id] = new_entry
                        new_cards_added = True
                        
                        if not any(r['id'] == card_id for r in results):
                            results.append(new_entry)
                            
                if new_cards_added:
                    print(f"[Magic] Cached {len(external_cards)} new cards from Scryfall.")
                    save_magic_db()
                    
            elif resp.status_code == 404:
                print(f"[Magic] No cards found on Scryfall for '{q}'.")
            else:
                 print(f"[Magic] Scryfall Error: {resp.status_code}")

        except Exception as e:
            print(f"[Magic] External search failed: {e}")

    return {"results": results[:20]}


# ---------------------------------------------------------
# ONE PIECE LOGIC  
# ---------------------------------------------------------

@app.get("/onepiece/search")
async def search_onepiece_card(q: str):
    """
    Search One Piece cards.
    Since we have a large local DB, we don't need external fallback.
    """
    if onepiece_db is None:
        return {"error": "One Piece database not loaded"}

    q_lower = q.lower()
    results = []

    # Local Search
    for card_id, data in onepiece_db.items():
        if q_lower in data['name'].lower():
            results.append({
                "id": data['id'],
                "name": data['name'],
                "image_url": data['image_url'],
                "set": data.get('set', ''),
                "rarity": data.get('rarity', ''),
                "type": data.get('type', ''),
                "text": data.get('text', ''),
                "color": data.get('color', ''),
                "cost": data.get('cost', ''),
                "power": data.get('power', ''),
                "counter": data.get('counter', '')
            })

    print(f"[OnePiece] Search for '{q}': found {len(results)} matches.")
    return {"results": results[:20]}


import json # Ensure json is imported for save logic
# Monkey patch compute_phash to accept img object directly
def compute_phash_direct(img):
    try:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (32, 32))
        dct = cv2.dct(np.float32(resized))
        dct_lowfreq = dct[0:8, 0:8]
        median = np.median(dct_lowfreq)
        return dct_lowfreq > median
    except:
        return None

# Override the import for the endpoint usage
import downloader
downloader.compute_phash = lambda path, img_object=None: compute_phash_direct(img_object) if img_object is not None else compute_phash_direct(cv2.imread(path))

