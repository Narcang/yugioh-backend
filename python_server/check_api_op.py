
import requests

def check_api(url):
    try:
        print(f"Checking API: {url}...")
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            print(f"✅ SUCCESS! {url}")
            try:
                data = resp.json()
                print(f"   Response type: {type(data)}")
                if isinstance(data, list):
                    print(f"   Items: {len(data)}")
                elif isinstance(data, dict):
                    print(f"   Keys: {list(data.keys())}")
            except:
                print("   Not JSON")
            return True
        else:
            print(f"❌ {resp.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")
    return False

apis = [
    "https://api.limitlesstcg.com/api/v1/cards", 
    "https://api.scryfall.com/cards/search?q=luffy", # Control
    "https://op-tcg.info/api/v1/cards",
    "https://optcg.gg/api/v1/cards",
    "https://api.gatcg.com/cards"
]

for a in apis:
    check_api(a)
