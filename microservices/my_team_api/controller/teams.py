from bson import ObjectId
from fastapi import APIRouter, HTTPException, Request, Response
from services.teams_service import TeamsService
from controller.ownership import current_user, owned_team
from services.calendar_service import CalendarService

router = APIRouter()
service = TeamsService()
calendar_service = CalendarService()

# Fields a user can set on their own team
EDITABLE = ("name", "active")


def editable(team: dict) -> dict:
    return {key: value for key, value in team.items() if key in EDITABLE}


@router.post("/teams", status_code=201)
async def create_team(team: dict, request: Request):
    data = editable(team)
    if not str(data.get("name", "")).strip():
        raise HTTPException(status_code=422, detail="El equipo necesita un nombre")
    user = current_user(request)
    # Inside a building period, or the first team between matchdays (FR-004)
    calendar = await calendar_service.calendar()
    problem = calendar.create_problem(await calendar_service.has_teams(user))
    if problem:
        raise HTTPException(status_code=423, detail=problem)
    await service.create_team({**data, "user_id": user, "league_id": calendar.league.id})
    return {"message": "El equipo fue creado correctamente"}


@router.get("/teams")
async def list_teams(request: Request):
    return await service.list_teams(current_user(request))


@router.delete("/teams", status_code=204)
async def delete_all_teams(request: Request):
    """Used when the user deletes their account: removes every team and squad of theirs."""
    await service.delete_all(current_user(request))
    return Response(status_code=204)


@router.get("/teams/{team_id}")
async def get_team(team_id: str, request: Request):
    return await owned_team(team_id, request)


@router.put("/teams/{team_id}")
async def update_team(team_id: str, team: dict, request: Request):
    await owned_team(team_id, request)
    await service.update_team(ObjectId(team_id), current_user(request), editable(team))
    return await owned_team(team_id, request)


@router.delete("/teams/{team_id}", status_code=204)
async def delete_team(team_id: str, request: Request):
    await owned_team(team_id, request)
    await service.delete_team(ObjectId(team_id), current_user(request))
    return Response(status_code=204)
