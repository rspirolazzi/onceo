from fastapi import APIRouter
from services.players_service import PlayersService

router = APIRouter()
service = PlayersService()

# Read only: league data arrives through RabbitMQ, never through the API


@router.get("/players/{player_id}")
async def get_player(player_id: str):
    return await service.find_one(player_id)
