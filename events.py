import requests
from datetime import datetime

def get_local_events(city, start_date, end_date, api_token):
    url = "https://www.eventbriteapi.com/v3/events/search/"

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    params = {
        "location.address": city,
        "start_date.range_start": f"{start_date}T00:00:00Z",
        "start_date.range_end": f"{end_date}T23:59:59Z",
        "sort_by": "date",
        "expand": "venue"
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        events = response.json().get("events", [])
        return [{
            "name": event["name"]["text"],
            "start": event["start"]["local"],
            "venue": event["venue"]["address"]["localized_address_display"]
        } for event in events if event.get("venue")]
    else:
        return []
