from fastapi import APIRouter, HTTPException, Request
from services.my_players_service import MyPlayersService

router = APIRouter()
service = MyPlayersService()

@router.get("/my-players/my-team/{my_team_id}")
async def get_players_by_team(my_team_id: str):
    players = await service.get_player_by_team(my_team_id)
    return players

@router.get("/my-players/{player_id}")
async def get_player_by_id(player_id: str):
    player = await service.get_player_by_id(player_id)
    return player

@router.put("/my-players/my-team/{my_team_id}")
async def update_players_by_team(my_team_id: str, data:list[dict]):
    updated_count = await service.update_players_by_team(my_team_id, data)
    if updated_count == 0:
        raise HTTPException(status_code=404, detail="No players were updated.")
    return {"message": f"{updated_count} players updated successfully."}

@router.post("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def update_players_add_team(my_team_id: str, player_id:str):
    updated_count = await service.update_player_by_team(my_team_id, player_id, {"starter":True})
    if updated_count == 0:
        raise HTTPException(status_code=404, detail="No players were updated.")
    return {"message": f"{updated_count} players updated successfully."}
@router.delete("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def update_players_delete_team(my_team_id: str, player_id:str):
    updated_count = await service.update_player_by_team(my_team_id, player_id, {"starter":False})
    if updated_count == 0:
        raise HTTPException(status_code=404, detail="No players were updated.")
    return {"message": f"{updated_count} players updated successfully."}