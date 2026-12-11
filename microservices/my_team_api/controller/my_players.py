from fastapi import APIRouter, Body, HTTPException, Request

from controller.ownership import owned_team
from services.squad_service import SquadError, SquadService

router = APIRouter()
service = SquadService()


async def answer(action):
    try:
        team = await action
    except SquadError as error:
        raise HTTPException(status_code=error.status, detail=error.detail)
    return await service.read(team)


@router.get("/my-players/my-team/{my_team_id}")
async def get_players_by_team(my_team_id: str, request: Request):
    return await service.read(await owned_team(my_team_id, request))


@router.put("/my-players/my-team/{my_team_id}")
async def update_players_by_team(my_team_id: str, request: Request, data=Body(...)):
    """Replaces the squad. Only the player ids are used (contracts/api.md)."""
    team = await owned_team(my_team_id, request)
    return await answer(service.save(team, data))


@router.post("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def add_starter(my_team_id: str, player_id: int, request: Request):
    team = await owned_team(my_team_id, request)
    return await answer(service.set_starter(team, player_id, True))


@router.delete("/my-players/my-team/{my_team_id}/starter/{player_id}")
async def remove_starter(my_team_id: str, player_id: int, request: Request):
    team = await owned_team(my_team_id, request)
    return await answer(service.set_starter(team, player_id, False))
