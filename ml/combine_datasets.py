import pandas as pd
import sqlite3
from pathlib import Path


# Locate project directory
project_directory = Path(__file__).resolve().parent.parent

# Load historical CSV
csv_path = project_directory / "ml" / "data" / "raw_measurements.csv"
csv_df = pd.read_csv(csv_path)


# Connect to current SQLite database
connection = sqlite3.connect(project_directory / "monitor.db")

# Retrieve current measurements
db_df = pd.read_sql_query("""
    SELECT
        m.measurement_id,
        m.endpoint_id,
        e.url,
        m.timestamp,
        m.response_ms,
        m.status_code,
        m.error_type
    FROM measurements AS m
    JOIN endpoints AS e
        ON m.endpoint_id = e.endpoint_id
    ORDER BY m.timestamp, m.measurement_id
""", connection)

connection.close()


# Combine both datasets
combined_df = pd.concat([csv_df, db_df], ignore_index=True)


# Identify duplicate measurements
duplicate_columns = [
    "endpoint_id",
    "url",
    "timestamp",
    "response_ms",
    "status_code",
    "error_type"
]

duplicates = combined_df.duplicated(
    subset=duplicate_columns,
    keep="first"
)

print("CSV measurements:", len(csv_df))
print("Database measurements:", len(db_df))
print("Duplicate measurements:", duplicates.sum())


# Remove duplicate measurements
combined_df = combined_df.drop_duplicates(
    subset=duplicate_columns,
    keep="first"
)


# Sort chronologically
combined_df = combined_df.sort_values(
    by=["timestamp", "endpoint_id"]
).reset_index(drop=True)


# Export combined dataset
output_path = project_directory / "ml" / "data" / "combined_measurements.csv"

combined_df.to_csv(output_path, index=False)


print("Combined measurements:", len(combined_df))
print("Saved to:", output_path)