import sqlite3

connection = sqlite3.connect("monitor.db")
connection.execute("PRAGMA foreign_keys = ON")

# Table for the different API's being recorded
connection.executescript("""
    CREATE TABLE IF NOT EXISTS endpoints (
        endpoint_id INTEGER PRIMARY KEY,
        url TEXT NOT NULL UNIQUE,
        is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
    );

    CREATE TABLE IF NOT EXISTS measurements (
        measurement_id INTEGER PRIMARY KEY,
        endpoint_id INTEGER NOT NULL,
        timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        response_ms REAL,
        status_code INTEGER,
        error_type TEXT,
        anomaly_value INTEGER,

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


def insert_measurement(url, response_ms, status_code, error_type, anomaly_value):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("SELECT endpoint_id from endpoints WHERE url = ?", (url,))

    result = cursor.fetchone() # returns tuple of first matching row
    if result is None:
        connection.close()
        raise ValueError(f"Endpoint not found: {url}")
    endpoint_id = result[0] # 0 index is the index of endpoint_id

    measurement = (endpoint_id, response_ms, status_code, error_type, anomaly_value)

    connection.execute("""
        INSERT INTO measurements (
            endpoint_id,
            response_ms,
            status_code,
            error_type,
            anomaly_value
        )     
        VALUES (?, ?, ?, ?, ?)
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


def get_endpoints():
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT endpoint_id, url
        FROM endpoints
        WHERE is_active = 1
    """)

    results = cursor.fetchall()
    connection.close()

    return results

def get_inactive_endpoints():
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT endpoint_id, url
        FROM endpoints
        WHERE is_active = 0
    """)

    results = cursor.fetchall()
    connection.close()

    return results

def deactivate_endpoint(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute(
        "UPDATE endpoints SET is_active = 0 WHERE endpoint_id = ?",
        (endpoint_id,)
    )

    connection.commit()

    updated_rows = cursor.rowcount

    connection.close()

    return updated_rows > 0

def reactivate_endpoint(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute(
        "UPDATE endpoints SET is_active = 1 WHERE endpoint_id = ?",
        (endpoint_id,)
    )

    connection.commit()

    updated_rows = cursor.rowcount

    connection.close()

    return updated_rows > 0 # change?

def get_measurements(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT *
        FROM measurements
        WHERE endpoint_id = ?
        ORDER BY timestamp DESC, measurement_id DESC
        LIMIT 100
    """, (endpoint_id,))

    results = cursor.fetchall()
    connection.close()

    return results

def get_successful_measurements(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT *
        FROM measurements
        WHERE endpoint_id = ?
        AND response_ms IS NOT NULL
        ORDER BY timestamp DESC, measurement_id DESC
        LIMIT 100
    """, (endpoint_id,))

    results = cursor.fetchall()
    connection.close()

    return results


def get_oldest_measurements(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT *
        FROM measurements
        WHERE endpoint_id = ?
        AND response_ms IS NOT NULL
        ORDER BY timestamp ASC, measurement_id ASC
        LIMIT 100
    """, (endpoint_id,))

    results = cursor.fetchall()
    connection.close()

    return results


def get_endpoint_uptime(endpoint_id, period):
    if period == "24h":
        time_modifier = "-24 hours"
    elif period == "7d":
        time_modifier = "-7 days"
    else:
        raise ValueError("Invalid uptime period")

    connection = sqlite3.connect("monitor.db")

    result = connection.execute("""
        SELECT
            COUNT(*),
            SUM(
                CASE
                    WHEN error_type IS NULL
                    AND status_code >= 200
                    AND status_code < 300
                    THEN 1
                    ELSE 0
                END
            )
        FROM measurements
        WHERE endpoint_id = ?
        AND timestamp >= datetime('now', ?)
    """, (endpoint_id, time_modifier)).fetchone()

    connection.close()

    total_checks, successful_checks = result

    if total_checks == 0:
        return None

    uptime = (successful_checks / total_checks) * 100

    return round(uptime, 2)

def get_endpoint_stats(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
        SELECT 
            endpoint_id, 
            ROUND(AVG(response_ms), 2) AS average_time,
            COUNT(*) total_checks,
            SUM(
                CASE WHEN status_code BETWEEN 200 AND 299 THEN 1 ELSE 0 
            END) AS successful_checks,
            ROUND(
                100.0 * SUM(CASE
                    WHEN status_code BETWEEN 200 AND 299 THEN 1
                    ELSE 0
                END) / NULLIF(COUNT(*), 0),
                2
            ) AS success_rate,
            SUM(
                CASE WHEN anomaly_value IS -1 THEN 1 ELSE 0
            END) AS anomaly_value
            FROM measurements
            WHERE endpoint_id = ?
            GROUP BY endpoint_id;
     """, (endpoint_id,))

    results = cursor.fetchone()
    connection.close()
    
    return results



def get_dates(endpoint_id):
    connection = sqlite3.connect("monitor.db")
    cursor = connection.execute("""
        SELECT DISTINCT DATE(timestamp) AS date_only
        FROM measurements
        WHERE endpoint_id = ?
        ORDER BY timestamp DESC
    """, (endpoint_id,))

    results = cursor.fetchall()
    connection.close()
    return results

def get_date_measurements(endpoint_id, date):
    connection = sqlite3.connect("monitor.db")
    
    cursor = connection.execute("""
        SELECT *
        FROM measurements
        WHERE endpoint_id = ? AND DATE(timestamp) = ?
        ORDER BY timestamp ASC
    """, (endpoint_id, date))

    results = cursor.fetchall()
    connection.close()
    return results

def get_anomalies(endpoint_id):
    connection = sqlite3.connect("monitor.db")

    cursor = connection.execute("""
    SELECT *
    FROM measurements
    WHERE endpoint_id = ?
    AND anomaly_value = -1
    ORDER BY timestamp ASC
    """, (endpoint_id,))

    result = cursor.fetchall()
    connection.close()
    return result
