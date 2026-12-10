from fastapi import APIRouter, HTTPException, Request
from bson import ObjectId
from services.teams_service import TeamsService

router = APIRouter()
service = TeamsService()

@router.post("/teams")
async def create_team(team: dict, request:Request):
    try:
        user_id = ObjectId(request.state.user['_id'])
        await service.create_team({**team, "user_id": user_id})
        return {"message": "El equipo fue creado correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/teams/{team_id}")
async def update_team(team_id: str, team: dict, request:Request):
    user_id = ObjectId(request.state.user['_id'])
    return await service.update_team(ObjectId(team_id), user_id, team)

@router.get("/teams")
async def list_teams(request:Request):
    user_id = ObjectId(request.state.user['_id'])
    return await service.list_teams(user_id)

@router.get("/teams/{team_id}")
async def get_team(team_id: str, request:Request):
    user_id = ObjectId(request.state.user['_id'])
    return await service.get_team(ObjectId(team_id), user_id)

@router.get("/teams/{team_id}/players")
async def list_teams(team_id: int, request:Request):
    user_id = ObjectId(request.state.user['_id'])
    return await service.list_of_players(team_id, user_id)

@router.delete("/teams/{team_id}")
async def delete_team(team_id: str, request:Request):
    user_id = ObjectId(request.state.user['_id'])
    return await service.delete_team(ObjectId(team_id), user_id)
