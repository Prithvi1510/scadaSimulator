from fastapi import APIRouter, Query
from app.services.park_overview_service import get_park_overview
# from schemas.park_overview_schema import ParkOverviewResponse

router = APIRouter(prefix="/api/park", tags=["Park Overview"])


@router.get("/overview")
def park_overview(park_id: str = Query(None)):
    return get_park_overview(park_id)
