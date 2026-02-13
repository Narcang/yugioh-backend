
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add parent directory to path to import main
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import app, search_pokemon_card, pokemon_db

class TestPokemonCache(unittest.IsolatedAsyncioTestCase):
    async def test_caching_logic(self):
        try:
            # 1. Setup: Clear DB entry for our test card
            test_card_name = "TestMewtwo"
            # Remove if exists
            keys_to_remove = [k for k, v in pokemon_db.items() if v['name'] == test_card_name]
            for k in keys_to_remove:
                del pokemon_db[k]
                
            print(f"\n[Test] Initial DB size: {len(pokemon_db)}")
            
            # 2. Mock requests.get to return a fake card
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
                
                # 3. First Search: Should call API
                print(f"[Test] Searching for '{test_card_name}' (Expect API call)...")
                res = await search_pokemon_card(test_card_name)
                
                # Verify result
                self.assertEqual(len(res['results']), 1, f"Expected 1 result, got {len(res['results'])}")
                self.assertEqual(res['results'][0]['name'], test_card_name)
                self.assertEqual(res['results'][0]['id'], "test-mewtwo-1")
                
                # Verify API was called
                mock_get.assert_called_once()
                print("[Test] API was called successfully.")
                
                # 4. Verify it's in DB now
                self.assertIn("test-mewtwo-1", pokemon_db, "Card not found in DB after fetch")
                print("[Test] Card is now in local DB.")
                
                # 5. Second Search: Should NOT call API
                mock_get.reset_mock()
                print(f"[Test] Searching for '{test_card_name}' again (Expect NO API call)...")
                res2 = await search_pokemon_card(test_card_name)
                
                # Verify result
                self.assertEqual(len(res2['results']), 1, f"Expected 1 result on second search, got {len(res2['results'])}")
                
                # Verify API was NOT called
                mock_get.assert_not_called()
                print("[Test] API was NOT called (Cache Hit!).")
        
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.fail(f"Test failed with exception: {e}")

if __name__ == "__main__":
    unittest.main()
