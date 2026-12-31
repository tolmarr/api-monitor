import joblib
import statistics
import pandas as pd
from database import get_successful_measurements
from database import get_oldest_measurements
from pathlib import Path

RESPONSE_MS_INDEX = 3
ml_dir = Path(__file__).resolve().parent
bundle = joblib.load(ml_dir / "model.joblib")

def calc_relative_latency(endpoint_id, response_ms):
    median = bundle["medians"].get(endpoint_id)
    if median is None:
        rows = get_oldest_measurements(endpoint_id)
        median = statistics.median([row[RESPONSE_MS_INDEX] for row in rows])
    return response_ms / median


# returns:     
# -1, meaning anomaly detected
# 1, no anomaly detected
def predict(endpoint_id, response_ms):
    measurements = [row[RESPONSE_MS_INDEX] for row in get_successful_measurements(endpoint_id) if row[RESPONSE_MS_INDEX] is not None]
    
    if len(measurements) < 100:
        return

    recent_avg = sum(measurements) / len(measurements)

    relative_latency = calc_relative_latency(endpoint_id, response_ms)
    recent_relative_latency = response_ms / recent_avg

    model = bundle["model"]

    X = pd.DataFrame(
    [[response_ms, relative_latency, recent_avg, recent_relative_latency]],
    columns=model.feature_names_in_,
    )

    return int(model.predict(X)[0])
