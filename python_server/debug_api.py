
import requests
import json

API_KEY = "b8c54c7d-be4f-437b-9784-da79bb48da9d"
URL = "https://api.pokemontcg.io/v2/cards"

def test_query(q_param):
    print(f"Testing query: {q_param}")
    try:
        resp = requests.get(
            URL, 
            params={"q": q_param, "pageSize": 1}, 
            headers={"X-Api-Key": API_KEY}
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            print(f"Count: {data.get('count', 0)}")
            if data.get('data'):
                print(f"Sample: {data['data'][0]['name']}")
        else:
            print(f"Error: {resp.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    # Test 1: Wildcard setup used in main.py
    test_query('name:"*Gholdengo*"')
    
    # Test 2: Simple name
    test_query('name:Gholdengo')
    
    # Test 3: Pikachu (known good)
    test_query('name:"*Pikachu*"')
