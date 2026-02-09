import requests
import time

SERVER = 'https://track-silent-pond-1528.fly.dev'  # no trailing slash

def safe_json(resp):
    try:
        return resp.json()
    except Exception:
        return None

# Ask server to request location
try:
    resp = requests.get(SERVER + '/request')
    print('request sent', resp.status_code)
    data = safe_json(resp)
    if data:
        print('response:', data)
    else:
        print('Non-JSON response:', resp.text[:200])
except Exception as e:
    print('Error contacting server:', e)
    exit(1)

# Poll for location
for i in range(20):
    try:
        r = requests.get(SERVER + '/last')
        data = safe_json(r)
        if not data:
            print('Server did not return JSON:', r.text[:200])
        elif data.get('status') == 'no data':
            print('waiting for location...')
        else:
            print('location received:')
            print(data)
            coords = data.get('coords', {})
            lat, lng = coords.get('lat'), coords.get('lng')
            if lat and lng:
                maps_url = f"https://maps.google.com/?q={lat},{lng}"
                print('Open in Google Maps:', maps_url)
            break
    except Exception as e:
        print('Error while polling:', e)
    time.sleep(1)
else:
    print('no location received within timeout')
