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

