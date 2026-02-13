
import requests

try:
    url = "https://optcgapi.com/api/allSetCards/"
    print(f"Fetching {url}...")
    resp = requests.get(url, timeout=10)
    data = resp.json()
    if data:
        print("Keys found:")
        for k in data[0].keys():
            print(f"- {k}")
            
        print("\nSample values:")
        for k, v in list(data[0].items())[:5]:
            print(f"{k}: {v}")
    else:
        print("No data returned")
except Exception as e:
    print(f"Error: {e}")
