
import requests
import json
import time

def test_magic_search():
    print("Testing Magic Search...")
    
    # 1. Local Search (Should be fast and found in seed)
    # "Sol Ring" is very popular, should be in our seed of 175 cards
    query = "Sol Ring"
    start = time.time()
    resp = requests.get(f"http://127.0.0.1:8000/magic/search?q={query}")
    print(f"Query: '{query}' -> Status: {resp.status_code}, Time: {time.time()-start:.3f}s")
    if resp.status_code == 200:
        results = resp.json().get('results', [])
        print(f"Found {len(results)} results.")
        if len(results) > 0:
            print("✅ Local Search Verified")
        else:
            print("⚠️ Local Search returned 0 results (Method might be working but card not in seed?)")
            
    # 2. External Fallback (Should be slower, fetch from Scryfall)
    # Search for something obscure but real
    query = "Black Lotus" 
    print(f"\nSearching for '{query}' (Expect Scryfall)...")
    start = time.time()
    resp = requests.get(f"http://127.0.0.1:8000/magic/search?q={query}")
    print(f"Query: '{query}' -> Status: {resp.status_code}, Time: {time.time()-start:.3f}s")
    
    if resp.status_code == 200:
        results = resp.json().get('results', [])
        print(f"Found {len(results)} results.")
        if len(results) > 0:
            print("✅ External Search Verified")
        else:
            print("❌ External Search failed to find card")

if __name__ == "__main__":
    try:
        test_magic_search()
    except Exception as e:
        print(f"Test failed: {e}")
