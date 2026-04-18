import urllib.request
import json

API_KEY = "b4f67f9e-818f-4201-a313-18ff455a9ad3"
URL = f"http://api.airvisual.com/v2/nearest_city?key={API_KEY}"

try:
    with urllib.request.urlopen(URL) as response:
        print("Status Code:", response.status)
        data = json.loads(response.read().decode())
        print("Response:", data)
except urllib.error.URLError as e:
    print("Error:", e.reason)
except Exception as e:
    print("Error:", str(e))
