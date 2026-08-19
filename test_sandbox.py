import os
import base64
import requests
import json

DATAFORSEO_API_KEY = os.environ.get("DATAFORSEO_API_KEY", "YOUR_BASE64_KEY_HERE")

url = "https://sandbox.dataforseo.com/v3/dataforseo_labs/google/related_keywords/live"

headers = {
    "Authorization": f"Basic {DATAFORSEO_API_KEY}",
    "Content-Type": "application/json",
}

payload = [
    {
        "keyword": "urgent care near me",
        "language_code": "en",
        "location_code": 2840,  # United States
        "limit": 10,
    }
]

response = requests.post(url, headers=headers, data=json.dumps(payload))

print("Status code:", response.status_code)
print(json.dumps(response.json(), indent=2))