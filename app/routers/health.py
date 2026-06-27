from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "service": "A6 Core Business",
        "status": "ok"
    }