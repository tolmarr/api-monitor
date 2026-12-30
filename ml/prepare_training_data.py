import pandas as pd
from pathlib import Path
import csv

def get_endpoint_median(endpoint_id):
    try:
        endpoint_medians = train_df.groupby("endpoint_id")["response_ms"].median()
        return endpoint_medians[endpoint_id]
    except KeyError:
        return -1



project_directory = Path(__file__).resolve().parent.parent
df = pd.read_csv(project_directory/"ml"/"data"/"combined_measurements.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp").reset_index(drop=True)



df = df.dropna(subset=["response_ms"])

df = df.drop(columns=["measurement_id", "url", "error_type", "status_code"])


df.to_csv(project_directory/"ml"/"data"/"cleaned_data.csv", index=False, encoding="utf-8")

# Calculate the 80/20 split point
split_index = int(len(df) * 0.8)

# Split chronologically
train_df = df.iloc[:split_index].copy()
test_df = df.iloc[split_index:].copy()


# features

endpoint_medians = train_df.groupby("endpoint_id")["response_ms"].median()

train_df["relative_latency"] = (
    train_df["response_ms"] / train_df["endpoint_id"].map(endpoint_medians)
)

test_df["relative_latency"] = (
    test_df["response_ms"] / test_df["endpoint_id"].map(endpoint_medians)
)


combined = pd.concat([train_df, test_df])
combined = combined.sort_values("timestamp").reset_index(drop=True)

past_100_avg = (
    combined.groupby('endpoint_id')['response_ms']
    .transform(lambda x: x.shift(1).rolling(100, min_periods=1).mean())
)

combined["recent_avg"] = past_100_avg
combined["recent_avg"] = combined["recent_avg"].fillna(combined["response_ms"])

combined["recent_relative_latency"] = (
    combined["response_ms"] / combined["recent_avg"]
)

train_df = combined.iloc[:split_index].copy()
test_df = combined.iloc[split_index:].copy()


print("\nTraining features:")
print(train_df.head(10))

print("\nTesting features:")
print(test_df.head(10))

print("\nMissing values:")
print(train_df.isna().sum())
print(test_df.isna().sum())

features = [
    "response_ms",
    "relative_latency",
    "recent_avg",
    "recent_relative_latency",
    "endpoint_id",
    "timestamp"
]

X_train = train_df[features]
X_test = test_df[features]

X_train.to_csv(project_directory/"ml"/"data"/"training_measurements.csv", index=False)
X_test.to_csv(project_directory/"ml"/"data"/"testing_measurements.csv", index=False)



print("X_train:", X_train.shape)
print("X_test:", X_test.shape)