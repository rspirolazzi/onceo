from bson import ObjectId
from fastapi import APIRouter, HTTPException, Request, Response
from services.teams_service import TeamsService
from controller.ownership import current_user, owned_team
from services.calendar_service import CalendarService
from services.league_service import naive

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
    # With the squad open, or the first team between matchdays (spec 006, FR-008)
    calendar = await calendar_service.calendar()
    problem = calendar.create_problem(await calendar_service.has_teams(user))
    if problem:
        raise HTTPException(status_code=423, detail=problem)
    team = {**data, "user_id": user, "league_id": calendar.league.id if calendar.league else None}
    if calendar.squad_closed():
        # A team that arrives late chooses its squad until its first matchday (research R4)
        team["squad_open_until"] = naive(calendar.late_squad_until())
    await service.create_team(team)
    return {"message": "El equipo fue creado correctamente"}


@router.get("/teams")
async def list_teams(request: Request):
    """The user's teams, each with its total: the sum of its history (spec 006, FR-018)."""
    return await service.list_teams(current_user(request), await calendar_service.calendar())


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
