
import asyncio
from unittest.mock import patch, MagicMock
import sys
import os
import traceback

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import app, search_pokemon_card, pokemon_db

async def run_test():
    try:
        print("--- STARTING TEST ---")
        # 1. Setup: Clear DB entry for our test card
        test_card_name = "TestMewtwo"
        # Remove if exists
        keys_to_remove = [k for k, v in pokemon_db.items() if v['name'] == test_card_name]
        for k in keys_to_remove:
            del pokemon_db[k]
            
        print(f"[Test] Initial DB size: {len(pokemon_db)}")
        
        # 2. Mock requests.get
        with patch('requests.get') as mock_get:
            # Configure mock response
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {
                "data": [{
                    "id": "test-mewtwo-1",
                    "name": test_card_name,
                    "images": {"large": "http://example.com/mewtwo.jpg"},
                    "set": {"name": "Test Set"},
                    "number": "1",
                    "types": ["Psychic"],
                    "supertype": "Pokémon"
                }]
            }
            mock_get.return_value = mock_resp
            
            # 3. First Search
            print(f"[Test] Searching for '{test_card_name}' (Expect API call)...")
            res = await search_pokemon_card(test_card_name)
            
            # Verify result
            print(f"[Test] Result count: {len(res.get('results', []))}")
            if len(res.get('results', [])) != 1:
                print("FAIL: Expected 1 result")
                sys.exit(1)
                
            if res['results'][0]['name'] != test_card_name:
                print(f"FAIL: Name mismatch. Got {res['results'][0]['name']}")
                sys.exit(1)

            # Verify API call
            if mock_get.call_count == 1:
                print("[Test] API was called successfully.")
            else:
                print(f"FAIL: API called {mock_get.call_count} times (Expected 1)")
                sys.exit(1)
                
            # 4. Verify DB
            if "test-mewtwo-1" in pokemon_db:
                print("[Test] Card is now in local DB.")
            else:
                print("FAIL: Card not found in pokemon_db")
                sys.exit(1)
                
            # 5. Second Search
            mock_get.reset_mock()
            print(f"[Test] Searching for '{test_card_name}' again (Expect NO API call)...")
            res2 = await search_pokemon_card(test_card_name)
            
            if len(res2.get('results', [])) != 1:
                print("FAIL: Expected 1 result on second search")
                sys.exit(1)
                
            if mock_get.call_count == 0:
                print("[Test] API was NOT called (Cache Hit!).")
            else:
                print(f"FAIL: API called {mock_get.call_count} times on second search (Expected 0)")
                sys.exit(1)
                
        print("--- TEST PASSED ---")

    except Exception:
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    loop.run_until_complete(run_test())
