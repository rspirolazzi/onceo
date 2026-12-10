from fastapi import APIRouter, HTTPException, Query
import logging
from services.players_service import PlayersService

router = APIRouter()
service = PlayersService()

@router.post("/players")
async def create_player(player: dict):
    return await service.create_player(player)

@router.put("/players/{player_id}")
async def update_player(player_id: str, player: dict):
    return await service.update_player(player_id, player)

@router.get("/players")
async def find_players(position: str = None, ignoreIds: str = None):
    """
    Find players with optional filters.
    :param position: Filter by position in statistics[0].games.position.
    :param ignoreIds: (Optional) Comma-separated IDs to ignore.
    """
    logging.info(f"Received position: {position}")  # Verifica si el parámetro se recibe
    query = {}
    if position:
        query["statistics.0.games.position"] = position
    # Add logic for ignoreIds if needed
    return await service.find(query=query)

@router.get("/players/{player_id}")
async def list_players(player_id:str):
    return await service.find_one(player_id)

@router.delete("/players/{player_id}")
async def delete_player(player_id: str):
    return await service.delete_player(player_id)
