from bson import ObjectId
from fastapi import HTTPException, Request
from services.teams_service import TeamsService

teams_service = TeamsService()


def current_user(request: Request) -> ObjectId:
    """The user of the token. The middleware already checked it has a valid _id."""
    return ObjectId(request.state.user["_id"])


async def owned_team(team_id: str, request: Request) -> dict:
    """The team, only if it belongs to whoever asks. Someone else's team answers as if it did not exist."""
    team = None
    if ObjectId.is_valid(team_id):
        team = await teams_service.get_team(ObjectId(team_id), current_user(request))
    if not team:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return team
