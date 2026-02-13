
import requests

def check_url(url):
    try:
        print(f"Checking {url}...")
        resp = requests.head(url, timeout=3)
        if resp.status_code == 200:
            print(f"✅ FOUND! {url}")
            return True
        else:
            print(f"❌ {resp.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")
    return False

urls = [
    "https://raw.githubusercontent.com/buhbbl/punk-records/main/data/cards.json",
    "https://raw.githubusercontent.com/buhbbl/punk-records/main/cards.json",
    "https://raw.githubusercontent.com/buhbbl/punk-records/main/dist/cards.json",
    "https://raw.githubusercontent.com/buhbbl/punk-records/main/data/cards/en.json",
    "https://raw.githubusercontent.com/buhbbl/punk-records/main/data/cards/en/OP01.json"
]

found = False
for u in urls:
    if check_url(u):
        found = True
        break

if not found:
    print("Could not find exact path. Will need to inspect repo structure.")
