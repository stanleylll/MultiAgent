import urllib.request
import json

url = "http://localhost:8000/ask"
data = {"question": "What is the difference between read_file and analyze?"}
json_data = json.dumps(data).encode("utf-8")

req = urllib.request.Request(
    url, 
    data=json_data, 
    headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
)

try:
    with urllib.request.urlopen(req) as response:
        print(f"Status Code: {response.getcode()}")
        response_body = response.read().decode("utf-8")
        print("Response:")
        print(json.dumps(json.loads(response_body), indent=2))
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    print(e.read().decode("utf-8"))
except Exception as e:
    print(f"Error: {e}")
