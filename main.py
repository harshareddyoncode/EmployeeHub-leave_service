
from fastapi import FastAPI, HTTPException, Header 
import httpx, asyncio, json

from rabbitmq_producer import publish_leave_event

from redis_config import redis_client

from pydantic import BaseModel, Field

from saga import execute_leave_saga

class LeaveRequest(BaseModel):
    employee_id: str
    leave_days: int = Field(ge=1, le=30)



app = FastAPI(
    title="EmployeeHub Leave Service",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Leave Service is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Leave Service"
    }


@app.get("/check-employee-service")
async def check_employee_service():

    url = "http://127.0.0.1:8005/"

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
            response.raise_for_status()

            return {
                "message": "Communication successful",
                "employee_service_response": response.json()
            }

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="EmployeeHub backend is unavailable"
        )





@app.get("/verify-employee/{employee_id}")
async def verify_employee(employee_id: str):

    url = f"http://127.0.0.1:8005/api/v1/employees/{employee_id}"

    # Maximum 3 attempts
    for attempt in range(3):

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:

                response = await client.get(url)

                response.raise_for_status()

                return {
                    "message": "Employee verified successfully",
                    "employee": response.json()
                }

        except httpx.HTTPStatusError as error:

            if error.response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail="Employee not found"
                )

            raise HTTPException(
                status_code=502,
                detail="EmployeeHub returned an error"
            )

        except httpx.RequestError:

            # Stop after the third failed attempt
            if attempt == 2:
                raise HTTPException(
                    status_code=503,
                    detail="EmployeeHub unavailable after 3 attempts"
                )

            # Wait 1 second, then 2 seconds
            await asyncio.sleep(attempt + 1)





# @app.post("/leaves")
# async def apply_leave(request: LeaveRequest, 
#                       idempotency_key: str = Header(..., alias="Idempotency-Key")):


#     employee_data = {
#         "employee_id": request.employee_id,
#         "employee_name": "Ravi",
#         "leave_days": request.leave_days
#     }

#     #publish_leave_event(employee_data)

#     return {
#         "message": "Leave application submitted",
#         "employee": employee_data
#     }



@app.post("/leaves")
async def apply_leave(
    request: LeaveRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key")
):
    employee_data = {
        "employee_id": request.employee_id,
        "employee_name": "Ravi",
        "leave_days": request.leave_days
    }

    redis_key = f"idempotency:{idempotency_key}"

    # 1. Check Redis
    cached_data = redis_client.get(redis_key)

    if cached_data:
        previous_data = json.loads(cached_data)

        # 2. Check if request details are identical
        if previous_data["request"] != employee_data:
            raise HTTPException(
                status_code=409,
                detail="Idempotency key reused with different request data"
            )

        return previous_data["response"]

    # 3. Process new request
    response = {
        "message": "Leave application submitted",
        "employee": employee_data
    }

    # 4. Store request and response in Redis
    redis_client.setex(
        redis_key,
        600,
        json.dumps({
            "request": employee_data,
            "response": response
        })
    )

    return response


@app.post("/saga/leaves")
async def apply_leave_saga(request: LeaveRequest):

    employee_data = {
        "employee_id": request.employee_id,
        "leave_days": request.leave_days
    }

    result = execute_leave_saga(employee_data)

    return result
