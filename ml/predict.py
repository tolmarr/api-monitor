import joblib
import statistics
from database import get_measurements
from database import get_oldest_measurements
from prepare_training_data import get_endpoint_median


def calc_relative_latency(endpoint_id, response_ms):
    median = get_endpoint_median(endpoint_id)
    if median == -1:
        median = statistics.median(get_oldest_measurements(endpoint_id))

    return response_ms / median
        

def predict(endpoint_id, response_ms):
    measurements = get_measurements(endpoint_id)
    
    if len(measurements) < 100:
        return

    recent_avg = 0
    
    for response in measurements:
        recent_avg = recent_avg + response[3]

    recent_avg = recent_avg / 100

    relative_latency = calc_relative_latency(endpoint_id, response_ms)
    recent_relative_latency = response_ms / recent_avg

    model = joblib.load("model_joblib")

    return model.predict([[response_ms, relative_latency, recent_avg, recent_relative_latency]])
