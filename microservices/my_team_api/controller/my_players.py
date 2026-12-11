from fastapi import APIRouter, HTTPException, Request
from services.my_players_service import MyPlayersService
from controller.ownership import owned_team

router = APIRouter()
service = MyPlayersService()


@router.get("/my-players/my-team/{my_team_id}")
async def get_players_by_team(my_team_id: str, request: Request):
    await owned_team(my_team_id, request)
    return await service.get_player_by_team(my_team_id)


@router.put("/my-players/my-team/{my_team_id}")
async def update_players_by_team(my_team_id: str, data: list[dict], request: Request):
    await owned_team(my_team_id, request)
    saved = await service.update_players_by_team(my_team_id, data)
    return {"message": f"{saved} players updated successfully."}


async def set_starter(my_team_id: str, player_id: str, starter: bool, request: Request):
    await owned_team(my_team_id, request)
    if not await service.update_player_by_team(my_team_id, player_id, {"starter": starter}):
        raise HTTPException(status_code=404, detail="El jugador no está en este equipo")
    return {"message": "1 players updated successfully."}


@router.post("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def add_starter(my_team_id: str, player_id: str, request: Request):
    return await set_starter(my_team_id, player_id, True, request)


@router.delete("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def remove_starter(my_team_id: str, player_id: str, request: Request):
    return await set_starter(my_team_id, player_id, False, request)
