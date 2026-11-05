import sqlite3

connection = sqlite3.connect("monitor.db")
connection.execute("PRAGMA foreign_keys = ON")

# Table for the different API's we are recording
connection.executescript("""
    CREATE TABLE IF NOT EXISTS endpoints (
        endpoint_id INTEGER PRIMARY KEY,
        url TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS measurements (
        measurement_id INTEGER PRIMARY KEY,
        endpoint_id INTEGER NOT NULL,
        timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        response_ms REAL,
        status_code INTEGER,
        error_type TEXT,

        FOREIGN KEY (endpoint_id) REFERENCES endpoints(endpoint_id)
    );
""")

connection.commit()
connection.close()

print("database made")

def insert_endpoints(urls):
    connection = sqlite3.connect("monitor.db")

    endpoints = [(url,) for url in urls]

    connection.executemany(
        "INSERT OR IGNORE INTO endpoints (url) VALUES (?)",
        endpoints
    )

    connection.commit()
    connection.close()


def insert_measurement(url, response_ms, status_code, error_type):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("SELECT endpoint_id from endpoints WHERE url = ?", (url,))

    result = cursor.fetchone() # returns tuple of first matching row
    if result is None:
        connection.close()
        raise ValueError(f"Endpoint not found: {url}")
    endpoint_id = result[0] # 0 index is the index of endpoint_id

    measurement = (endpoint_id, response_ms, status_code, error_type)

    connection.execute("""
        INSERT INTO measurements (
            endpoint_id,
            response_ms,
            status_code,
            error_type
        )     
        VALUES (?, ?, ?, ?)
    """, measurement)

    connection.commit()
    connection.close()


def get_avg_response():
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT
            e.url,
            ROUND(AVG(m.response_ms), 2) AS average_time
        FROM measurements as m
        JOIN endpoints as e
            ON m.endpoint_id = e.endpoint_id
        GROUP BY e.endpoint_id , e.url
    """)
    results = cursor.fetchall()
    connection.close()

    return results
