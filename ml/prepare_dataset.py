import sqlite3
import csv
from pathlib import Path

project_directory = Path(__file__).resolve().parent.parent

connection = sqlite3.connect(project_directory / "monitor.db")

cursor = connection.cursor()

cursor.execute("""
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
    ORDER BY 
        m.timestamp, m.measurement_id
""")

measurements = cursor.fetchall()

connection.close()


with open(project_directory/"ml"/"data"/'raw_measurements.csv', 'w', newline="") as new_file:
    csv_writer = csv.writer(new_file)

    headers = ['measurement_id', 'endpoint_id', 'url', 'timestamp', 'response_ms', 'status_code', 'error_type']
    csv_writer.writerow(headers)
    for line in measurements:
        csv_writer.writerow(line)

