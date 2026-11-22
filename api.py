from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel, HttpUrl
from database import insert_endpoints
from fastapi.middleware.cors import CORSMiddleware
from database import get_endpoints
from database import get_measurements
from database import get_endpoint_stats
from database import deactivate_endpoint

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
            "status_code": status_code, "error_type": error_type
         } 
         for measurement_id, endpoint_id, timestamp, response_ms, 
            status_code, error_type in results
    ]


@app.get("/endpoints/{endpoint_id}/stats")

def list_endpoint_stats(endpoint_id: int):
    result = get_endpoint_stats(endpoint_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No statistics found for this endpoint"
        )

    endpoint_id, average_response, total_checks, successful_checks, success_rate = result

    return {
           "endpoint_id": endpoint_id,
           "average_response": average_response,
           "total_checks": total_checks,
           "successful_checks": successful_checks,
           "success_rate": success_rate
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