import requests

# Replace with your repo and asset_id
owner = "EASWAY"
repo = "ONETAP"
asset_id = "333816488"  # example: 123456

url = f"https://api.github.com/repos/{owner}/{repo}/releases/assets/{asset_id}"

headers = {"Accept": "application/vnd.github+json"}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    data = response.json()
    print(f"File: {data['name']}")
    print(f"Downloads: {data['download_count']}")
else:
    print(f"Error: {response.status_code}")
    print(response.json())
