from fastapi import APIRouter
from services.teams_service import TeamsService

router = APIRouter()
service = TeamsService()

# Read only: league data arrives through RabbitMQ, never through the API


@router.get("/teams")
async def list_teams():
    return await service.list_teams()


@router.get("/teams/{team_id}/players")
async def list_players_of_team(team_id: str):
    return await service.list_of_players(team_id)
