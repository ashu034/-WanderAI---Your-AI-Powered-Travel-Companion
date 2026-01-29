import requests

def get_coordinates(city, api_key):
    url = f"https://api.opentripmap.com/0.1/en/places/geoname?name={city}&apikey={api_key}"
    res = requests.get(url).json()
    return res.get("lat"), res.get("lon")

def get_place_details(xid, api_key):
    url = f"https://api.opentripmap.com/0.1/en/places/xid/{xid}?apikey={api_key}"
    res = requests.get(url).json()
    return res

def get_places(lat, lon, api_key, radius=5000, limit=20):
    url = (
        f"https://api.opentripmap.com/0.1/en/places/radius?"
        f"radius={radius}&lon={lon}&lat={lat}&format=json&limit={limit}&apikey={api_key}"
    )
    res = requests.get(url).json()

    detailed_places = []
    for place in res:
        xid = place.get('xid')
        if xid:
            details = get_place_details(xid, api_key)
            detailed_place = {
                "name": details.get("name", "Unknown"),
                "kinds": details.get("kinds", "")
            }
            detailed_places.append(detailed_place)

    return detailed_places
