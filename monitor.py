import requests
import time
from database import get_endpoints, insert_measurement
from ml.predict import predict


while True:
    endpoints = get_endpoints()

    for endpoint_id, url in endpoints:
        try:
            response = requests.get(url, timeout=10)
        
            response_ms = response.elapsed.total_seconds() * 1000

            anomaly_value = predict(endpoint_id, response_ms)

            print(f"{url} | Status: {response.status_code} | {response_ms:.2f} ms | {anomaly_value}")
            
            insert_measurement(url, response_ms, response.status_code, None, anomaly_value)


        except requests.exceptions.RequestException as e:
            print(f"{url} | Error: {type(e).__name__}")
            insert_measurement(url, None, None, type(e).__name__)

    time.sleep(60)


    