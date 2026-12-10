from fastapi import APIRouter, HTTPException
from services.teams_service import TeamsService

router = APIRouter()
service = TeamsService()

@router.post("/teams")
async def create_team(team: dict):
    return await service.create_team(team)

@router.put("/teams/{team_id}")
async def update_team(team_id: str, team: dict):
    return await service.update_team(team_id, team)

@router.get("/teams")
async def list_teams():
    return await service.list_teams()

@router.get("/teams/{team_id}/players")
async def list_teams(team_id: str):
    return await service.list_of_players(team_id)

@router.delete("/teams/{team_id}")
async def delete_team(team_id: str):
    return await service.delete_team(team_id)
