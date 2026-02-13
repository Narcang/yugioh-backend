
import requests
import time

def test_url(url, name):
    print(f"Testing {name} ({url})...")
    try:
        start = time.time()
        resp = requests.get(url, timeout=5)
        print(f"[{name}] Status: {resp.status_code}, Time: {time.time() - start:.2f}s")
    except Exception as e:
        print(f"[{name}] Failed: {e}")

if __name__ == "__main__":
    test_url("https://www.google.com", "Google")
    test_url("https://api.pokemontcg.io/v2/cards?pageSize=1", "PokemonAPI")
