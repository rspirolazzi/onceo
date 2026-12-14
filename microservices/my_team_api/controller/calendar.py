from fastapi import APIRouter, Request

from controller.ownership import current_user, owned_team
from services.calendar_service import CalendarService

router = APIRouter()
service = CalendarService()


@router.get("/calendar")
async def calendar(request: Request, team: str | None = None):
    """Whether the squad and the starters can change, until when, and whether the user can create a team
    (spec 006, contracts/api.md). With ?team=, the squad of that team, which may have arrived late."""
    user = current_user(request)
    owned = await owned_team(team, request) if team else None
    return (await service.calendar()).status(await service.has_teams(user), owned)
