from fastapi import APIRouter

router = APIRouter(prefix="/rides", tags=["rides"])
@router.get("/")
def get_rides():
    return {"message": "List of rides"}

