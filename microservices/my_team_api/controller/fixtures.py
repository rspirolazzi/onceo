from fastapi import APIRouter
from services.fixtures_service import FixturesService

router = APIRouter()
service = FixturesService()

# Read only: matches arrive through RabbitMQ, never through the API


@router.get("/fixtures/{season}")
async def list_fixtures(season: str):
    return await service.list_fixtures(season)
