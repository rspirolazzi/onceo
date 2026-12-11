from fastapi import APIRouter
from services.players_service import PlayersService

router = APIRouter()
service = PlayersService()

# Read only: league players arrive through RabbitMQ, never through the API


@router.get("/players")
async def find_players(position: str = None):
    """Players eligible for a team, optionally filtered by statistics[0].games.position."""
    query = {"statistics.0.games.position": position} if position else {}
    return await service.find(query=query)


@router.get("/players/{player_id}")
async def get_player(player_id: int):
    return await service.find_one(player_id)
