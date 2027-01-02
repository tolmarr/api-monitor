from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel, HttpUrl
from database import insert_endpoints
from fastapi.middleware.cors import CORSMiddleware
from database import get_endpoints
from database import get_measurements
from database import get_endpoint_stats
from database import deactivate_endpoint
from database import reactivate_endpoint
from database import get_inactive_endpoints
from database import get_endpoint_uptime
from database import get_dates
from database import get_date_measurements
from database import get_anomalies

app = FastAPI()

# tells FastAPI to allow GET req from React development server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

class EndpointCreate(BaseModel):
    url: HttpUrl

@app.get("/endpoints")
def list_endpoints():
    results = get_endpoints()

    return [
         {"endpoint_id": endpoint_id, "url": url}
         for endpoint_id, url in results
    ]

@app.get("/endpoints/inactive")
def list_inactive_endpoints():
    results = get_inactive_endpoints()
    return [
         {"endpoint_id": endpoint_id, "url": url}
         for endpoint_id, url in results
    ]

@app.post("/endpoints", status_code=201)
def create_endpoint(endpoint: EndpointCreate):
    url = str(endpoint.url)

    insert_endpoints([url])

    return {
        "message": "Endpoint registered successfully",
        "url": url
    }

@app.get("/endpoints/{endpoint_id}/measurements")
def list_measurements(endpoint_id: int):
    results = get_measurements(endpoint_id)

    return [
        {"measurement_id": measurement_id, "endpoint_id": endpoint_id,
            "timestamp": timestamp, "response_ms": response_ms,
            "status_code": status_code, "error_type": error_type, "anomaly_value": anomaly_value
         } 
         for measurement_id, endpoint_id, timestamp, response_ms, 
            status_code, error_type, anomaly_value in results
    ]


@app.get("/endpoints/{endpoint_id}/stats")
def list_endpoint_stats(endpoint_id: int):
    result = get_endpoint_stats(endpoint_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No statistics found for this endpoint"
        )

    endpoint_id, average_response, total_checks, successful_checks, success_rate, anomaly_value = result

    return {
           "endpoint_id": endpoint_id,
           "average_response": average_response,
           "total_checks": total_checks,
           "successful_checks": successful_checks,
           "success_rate": success_rate,
           "anomaly_value": anomaly_value
        }

@app.patch("/endpoints/{endpoint_id}")
def deactivate_endpoint_route(endpoint_id: int):
    success = deactivate_endpoint(endpoint_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    return {"message": "Endpoint deactivated successfully"}

@app.patch("/endpoints/{endpoint_id}/reactivate")
def reactivate_endpoint_route(endpoint_id: int):
    success = reactivate_endpoint(endpoint_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    return {"message":"Endpoint reactivated successfully"}

@app.get("/endpoints/{endpoint_id}/uptime")
def endpoint_uptime(endpoint_id: int):
    uptime_24h = get_endpoint_uptime(endpoint_id, "24h")
    uptime_7d = get_endpoint_uptime(endpoint_id, "7d")

    return {
        "uptime_24h": uptime_24h,
        "uptime_7d": uptime_7d
    }

@app.get("/endpoints/{endpoint_id}/dates")
def list_dates(endpoint_id: int):
    result = get_dates(endpoint_id)
    return [
        date_only[0]
        for date_only in result
    ]

@app.get("/endpoints/{endpoint_id}/measurements/{date}")
def list_date_measurements(endpoint_id: int, date: str):
    result = get_date_measurements(endpoint_id, date)
    return [
        {"measurement_id": measurement_id, "endpoint_id": endpoint_id,
            "timestamp": timestamp, "response_ms": response_ms,
            "status_code": status_code, "error_type": error_type
        } 
            for measurement_id, endpoint_id, timestamp, response_ms, 
            status_code, error_type in result
    ]

@app.get("/endpoints/{endpoint_id}/anomalies")
def list_anomalies(endpoint_id: int):
    result = get_anomalies(endpoint_id)
    return [
        {"measurement_id": measurement_id, "endpoint_id": endpoint_id,
                    "timestamp": timestamp, "response_ms": response_ms,
                    "status_code": status_code, "error_type": error_type, "anomaly_value": anomaly_value
        } 
            for measurement_id, endpoint_id, timestamp, response_ms, 
            status_code, error_type, anomaly_value in result
    ]