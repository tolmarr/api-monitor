import pandas as pd
from pathlib import Path

project_directory = Path(__file__).resolve().parent.parent
df = pd.read_csv(project_directory/"ml"/"data"/"combined_measurements.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp").reset_index(drop=True)

def average_response():
    print("Average response times:")
    print(df.loc[df["endpoint_id"] == 1, "measurement_id"].count(), df.loc[df["endpoint_id"] == 1, "response_ms"].mean())
    print(df.loc[df["endpoint_id"] == 2, "measurement_id"].count(), df.loc[df["endpoint_id"] == 2, "response_ms"].mean())
    print(df.loc[df["endpoint_id"] == 3, "measurement_id"].count(), df.loc[df["endpoint_id"] == 3, "response_ms"].mean())
    print(df.loc[df["endpoint_id"] == 4, "measurement_id"].count(), df.loc[df["endpoint_id"] == 4, "response_ms"].mean())

def median_response():
    print("Median response times:")
    print(df.loc[df["endpoint_id"] == 1, "measurement_id"].count(), df.loc[df["endpoint_id"] == 1, "response_ms"].median())
    print(df.loc[df["endpoint_id"] == 2, "measurement_id"].count(), df.loc[df["endpoint_id"] == 2, "response_ms"].median())
    print(df.loc[df["endpoint_id"] == 3, "measurement_id"].count(), df.loc[df["endpoint_id"] == 3, "response_ms"].median())
    print(df.loc[df["endpoint_id"] == 4, "measurement_id"].count(), df.loc[df["endpoint_id"] == 4, "response_ms"].median())

def quartile_measurements():
    print("25h and 75th quantiles and their min/max measurements:")
    print(df.loc[df["endpoint_id"] == 1, "response_ms"].quantile([0.25,0.75]), 
        df.loc[df["endpoint_id"] == 1, "response_ms"].min(), 
        df.loc[df["endpoint_id"] == 1, "response_ms"].max())

    print(df.loc[df["endpoint_id"] == 2, "response_ms"].quantile([0.25,0.75]), 
        df.loc[df["endpoint_id"] == 2, "response_ms"].min(), 
        df.loc[df["endpoint_id"] == 2, "response_ms"].max())

    print(df.loc[df["endpoint_id"] == 3, "response_ms"].quantile([0.25,0.75]), 
        df.loc[df["endpoint_id"] == 3, "response_ms"].min(), 
        df.loc[df["endpoint_id"] == 3, "response_ms"].max())

    print(df.loc[df["endpoint_id"] == 4, "response_ms"].quantile([0.25,0.75]), 
        df.loc[df["endpoint_id"] == 4, "response_ms"].min(), 
        df.loc[df["endpoint_id"] == 4, "response_ms"].max())

def five_smallest_largest():
    print("The 5 smallest measurements:")
    print(df.loc[df["endpoint_id"] == 1].nsmallest(5, "response_ms"),
          df.loc[df["endpoint_id"] == 1].nlargest(5, "response_ms"))
    
    print(df.loc[df["endpoint_id"] == 2].nsmallest(5, "response_ms"),
          df.loc[df["endpoint_id"] == 2].nlargest(5, "response_ms"))

    print(df.loc[df["endpoint_id"] == 3].nsmallest(5, "response_ms"),
          df.loc[df["endpoint_id"] == 3].nlargest(5, "response_ms"))

    print(df.loc[df["endpoint_id"] == 4].nsmallest(5, "response_ms"),
          df.loc[df["endpoint_id"] == 4].nlargest(5, "response_ms"))

    

def connection_errors():
    print("Number of connection errors per endpoint:")
    print(df.loc[df["endpoint_id"] == 1, "error_type"].loc[df["error_type"] == "ConnectionError"].count())
    print(df.loc[df["endpoint_id"] == 2, "error_type"].loc[df["error_type"] == "ConnectionError"].count())
    print(df.loc[df["endpoint_id"] == 3, "error_type"].loc[df["error_type"] == "ConnectionError"].count())
    print(df.loc[df["endpoint_id"] == 4, "error_type"].loc[df["error_type"] == "ConnectionError"].count())

def summarize():
    print("Response times per endpoint:")
    print(df.groupby("endpoint_id")["response_ms"].describe(percentiles=[0.25,0.5,0.75,0.95]))

    print("\nErrors per endpoint:")
    print(pd.crosstab(df["endpoint_id"], df["error_type"].fillna("none")))

    for endpoint_id, group in df.groupby("endpoint_id"):
        print(f"\nEndpoint {endpoint_id}: 5 fastest and 5 slowest")
        print(group.nsmallest(5, "response_ms"))
        print(group.nlargest(5, "response_ms"))

    df["failed"] = df["response_ms"].isna()

    print(df["failed"].sum())
    print(df.loc[df["failed"], "error_type"].value_counts(dropna=False))
    print(df.groupby("endpoint_id")["failed"].mean() * 100)  # failure %

    ok = df[~df["failed"]].copy()  # use this for response time analysis
    
    ok["timestamp"] = pd.to_datetime(ok["timestamp"])
    slow = ok[ok["response_ms"] > 2000]

    print(slow["endpoint_id"].value_counts())
    print(slow["timestamp"].dt.floor("h").value_counts().head(10))

    filtered_times = df[
        df["timestamp"].dt.strftime("%Y-%m-%d %H:%M").str.startswith("2026-12-16 23:4")
    ].groupby("endpoint_id")

    for endpoint_id, group in filtered_times:
        print(endpoint_id)
        print(group)

    
def relative_latency():
    df["relative_latency"] = df["response_ms"] / df.groupby("endpoint_id")["response_ms"].transform("median")
    print(df[["endpoint_id", "response_ms", "relative_latency"]].head())
    print(df["relative_latency"].isna().sum())

def recent_avg():
    past_100_avg = (
    df.groupby('endpoint_id')['response_ms']
    .transform(lambda x: x.shift(1).rolling(100, min_periods=1).mean())
    )

    df["recent_avg"] = past_100_avg
    df["recent_avg"] = df["recent_avg"].fillna(df["response_ms"])

    
    print(df[["endpoint_id", "timestamp", "response_ms", "recent_avg"]].head(10))

def recent_relative_latency():
    df["recent_relative_latency"] = df["response_ms"] / df["recent_avg"]
    print(df[["endpoint_id", "timestamp", "response_ms", "recent_avg", "recent_relative_latency"]].head(10))

def main():
    
    print(df.shape)
   

    #average_response()
    #median_response()
    #quartile_measurements()
    #five_smallest_largest()
    #connection_errors()
    #summarize()
    relative_latency()
    recent_avg()
    recent_relative_latency()
    
if __name__ == "__main__":
    main()
