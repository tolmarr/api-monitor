import requests
import time
from database import get_endpoints, insert_measurement, deactivate_endpoint

while True:
    endpoints = get_endpoints()

    for endpoint_id, url in endpoints:
        try:
            response = requests.get(url, timeout=10)
            response_ms = response.elapsed.total_seconds() * 1000

            print(f"{url} | Status: {response.status_code} | {response_ms:.2f} ms")
            insert_measurement(url, response_ms, response.status_code, None)

        except requests.exceptions.RequestException as e:
            print(f"{url} | Error: {type(e).__name__}")
            insert_measurement(url, None, None, type(e).__name__)

    time.sleep(60)


    