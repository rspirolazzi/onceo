from fastapi import APIRouter, Request

from controller.ownership import current_user
from services.calendar_service import CalendarService

router = APIRouter()
service = CalendarService()


@router.get("/calendar")
async def calendar(request: Request):
    """Whether changes are open, until when, and whether the user can create a team (spec 005)."""
    user = current_user(request)
    return (await service.calendar()).status(await service.has_teams(user))
