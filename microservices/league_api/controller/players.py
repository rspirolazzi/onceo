from fastapi import APIRouter, HTTPException
from services.players_service import PlayersService

router = APIRouter()
service = PlayersService()

@router.post("/players")
async def create_player(player: dict):
    return await service.create_player(player)

@router.put("/players/{player_id}")
async def update_player(player_id: str, player: dict):
    return await service.update_player(player_id, player)

@router.get("/players/{player_id}")
async def list_players(player_id:str):
    return await service.find_one(player_id)

@router.delete("/players/{player_id}")
async def delete_player(player_id: str):
    return await service.delete_player(player_id)
