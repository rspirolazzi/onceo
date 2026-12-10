from fastapi import APIRouter, HTTPException
from services.fixtures_service import FixturesService

router = APIRouter()
service = FixturesService()

@router.post("/fixtures")
async def create_fixture(fixture: dict):
    return await service.create_fixture(fixture)

@router.put("/fixtures/{fixture_id}")
async def update_fixture(fixture_id: str, fixture: dict):
    return await service.update_fixture(fixture_id, fixture)

@router.get("/fixtures/{season}")
async def list_fixtures(season:str):
    return await service.list_fixtures(season)

@router.delete("/fixtures/{fixture_id}")
async def delete_fixture(fixture_id: str):
    return await service.delete_fixture(fixture_id)
