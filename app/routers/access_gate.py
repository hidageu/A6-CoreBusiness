import os
import httpx
from fastapi import APIRouter, HTTPException

router = APIRouter()

A3_BASE_URL = os.getenv("A3_BASE_URL", "http://172.20.10.3:8000")
A3_AUTH_TOKEN = os.getenv("A3_AUTH_TOKEN", "lab-token")


@router.get("/integration/a3/health")
async def check_a3_health():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{A3_BASE_URL}/health")
            response.raise_for_status()
            return {
                "success": True,
                "message": "A3 Access Gate is available",
                "data": response.json()
            }

    except httpx.TimeoutException:
        raise HTTPException(status_code=503, detail="A3 service timeout")

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=503,
            detail=f"A3 returned error status {e.response.status_code}"
        )

    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Cannot connect to A3 service")


@router.get("/integration/a3/access-logs")
async def get_a3_access_logs():
    try:
        headers = {
            "Authorization": f"Bearer {A3_AUTH_TOKEN}"
        }

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"{A3_BASE_URL}/access/logs/recent?limit=10",
                headers=headers
            )
            response.raise_for_status()

            return {
                "success": True,
                "message": "A3 access logs fetched successfully",
                "data": response.json()
            }

    except httpx.TimeoutException:
        raise HTTPException(status_code=503, detail="A3 service timeout")

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=503,
            detail=f"A3 returned error status {e.response.status_code}"
        )

    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Cannot connect to A3 service")