from sklearn.ensemble import IsolationForest
from pathlib import Path
import pandas as pd
import joblib

project_directory = Path(__file__).resolve().parent.parent

train_df = pd.read_csv(project_directory/"ml"/"data"/"training_measurements.csv")
test_df = pd.read_csv(project_directory/"ml"/"data"/"testing_measurements.csv")

features = [
    "response_ms",
    "relative_latency",
    "recent_avg",
    "recent_relative_latency"
]

X_train = train_df[features]
X_test = test_df[features]

iso_forest = IsolationForest(contamination=0.05, random_state=42) 
iso_forest.fit(X_train)
test_df["anomaly"] = iso_forest.predict(X_test)
    
medians = train_df.groupby("endpoint_id")["response_ms"].median().to_dict()

joblib.dump(
    {"model": iso_forest, "medians": medians},
    project_directory/"ml"/"model.joblib",
)


    