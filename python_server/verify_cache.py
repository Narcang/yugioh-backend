
import requests
import time
import sys
import json

BASE_URL = "http://127.0.0.1:8000"
POKEMON_SEARCH_URL = f"{BASE_URL}/pokemon/search"

def verify_search():
    # 1. First search for a new card (cache miss -> external API)
    query = "Gholdengo"
    print(f"--- 1. Searching for '{query}' (Expect slow response & external API fetch) ---")
    start_time = time.time()
    try:
        resp = requests.get(POKEMON_SEARCH_URL, params={"q": query})
        data = resp.json()
        duration = time.time() - start_time
        print(f"Response Time: {duration:.2f}s")
        print(f"Results Count: {len(data.get('results', []))}")
        
        if len(data.get('results', [])) == 0:
            print("ERROR: No results found! Is external API working?")
            return False
            
    except Exception as e:
        print(f"Request Error: {e}")
        return False
        
    # 2. Second search for same card (cache hit -> local DB)
    print(f"\n--- 2. Searching for '{query}' AGAIN (Expect fast response & local DB hit) ---")
    start_time = time.time()
    try:
        resp = requests.get(POKEMON_SEARCH_URL, params={"q": query})
        data = resp.json()
        duration = time.time() - start_time
        print(f"Response Time: {duration:.2f}s")
        print(f"Results Count: {len(data.get('results', []))}")
        
        if duration > 1.0: # 1s threshold is generous for local DB
             print("WARNING: Second search was slow. Is cache working?")
        else:
             print("SUCCESS: Second search was fast!")
             
    except Exception as e:
        print(f"Request Error: {e}")
        return False

    return True

if __name__ == "__main__":
    try:
        if verify_search():
            print("\nVERIFICATION PASSED")
            sys.exit(0)
        else:
            print("\nVERIFICATION FAILED")
            sys.exit(1)
    except Exception as e:
        print(f"Unhandled error: {e}")
        sys.exit(1)
