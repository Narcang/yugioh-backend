
import requests
import json
import time

def verify_card_text():
    query = "Counterspell"
    print(f"Searching for '{query}'...")
    
    resp = requests.get(f"http://127.0.0.1:8000/magic/search?q={query}")
    
    if resp.status_code == 200:
        data = resp.json()
        results = data.get('results', [])
        print(f"Found {len(results)} results.")
        
        for r in results:
            print(f"- {r['name']}")
            print(f"  Oracle Text: {r.get('oracle_text')}")
            
            if not r.get('oracle_text'):
                print("  ⚠️ WARNING: No oracle text found!")
    else:
        print("Error:", resp.status_code)

if __name__ == "__main__":
    verify_card_text()
