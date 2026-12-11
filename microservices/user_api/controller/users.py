from bson import ObjectId
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator

from config import get_config
from services.photos_service import MAX_BYTES, PhotoError, PhotosService
from services.users_service import UserService

config = get_config()
LEGAL_VERSION = str(config["legal"]["version"])

router = APIRouter()
user_service = UserService()
photos_service = PhotosService()

Name = Field(min_length=1, max_length=60)
Age = Field(ge=0, le=120, strict=True)


def clean_name(value):
    return value.strip() if isinstance(value, str) else value


class Registration(BaseModel):
    name: str = Name
    age: int = Age
    accepted_version: str

    _name = field_validator("name", mode="before")(clean_name)


class ProfileChange(BaseModel):
    name: str | None = Name
    age: int | None = Age

    _name = field_validator("name", mode="before")(clean_name)


class Acceptance(BaseModel):
    version: str


def login_of(request: Request) -> dict:
    """Who is asking, from the token the web signs after Google sign-in."""
    claims = request.state.user
    if not all(isinstance(claims.get(key), str) and claims[key] for key in ("provider", "id", "email")):
        raise HTTPException(status_code=401, detail="Invalid token")
    return claims


async def account_of(request: Request) -> dict:
    login = login_of(request)
    user = await user_service.find_by_login(login["provider"], login["id"])
    if not user:
        raise HTTPException(status_code=404, detail="Account not found")
    return user


def require_current(version: str):
    if version != LEGAL_VERSION:
        raise HTTPException(status_code=422, detail="Esa no es la versión vigente de los términos")


async def view(user: dict):
    return user_service.public(user, LEGAL_VERSION, await user_service.has_photo(user["_id"]))


@router.get("/legal")
async def legal():
    return {"version": LEGAL_VERSION}


@router.get("/me")
async def get_me(request: Request):
    return await view(await account_of(request))


@router.post("/me")
async def register(data: Registration, request: Request, response: Response):
    """Creates the account only now, with age and acceptance (FR-004). Nothing is saved before."""
    require_current(data.accepted_version)
    user, created = await user_service.create_or_complete(login_of(request), data.name, data.age, LEGAL_VERSION)
    response.status_code = 201 if created else 200
    return await view(user)


@router.patch("/me")
async def update_me(data: ProfileChange, request: Request):
    user = await account_of(request)
    changes = data.model_dump(exclude_none=True)
    if changes:
        user = await user_service.update_profile(user["_id"], changes)
    return await view(user)


@router.post("/me/acceptance")
async def accept(data: Acceptance, request: Request):
    require_current(data.version)
    user = await account_of(request)
    return await view(await user_service.accept(user["_id"], LEGAL_VERSION))


@router.delete("/me", status_code=204)
async def delete_me(request: Request):
    user = await account_of(request)
    await user_service.delete(ObjectId(user["_id"]))
    return Response(status_code=204)


@router.put("/me/photo", status_code=204)
async def upload_photo(request: Request):
    user = await account_of(request)
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="La foto puede pesar hasta 2 MB")
    try:
        await photos_service.save(user["_id"], await request.body(), request.headers.get("content-type"))
    except PhotoError as error:
        raise HTTPException(status_code=error.status, detail=error.detail)
    return Response(status_code=204)


@router.get("/me/photo")
async def get_photo(request: Request):
    user = await account_of(request)
    content = await photos_service.get(user["_id"])
    if content is None:
        raise HTTPException(status_code=404, detail="No subiste una foto")
    # Only its owner sees it: never cached by shared caches
    return Response(content=content, media_type="image/webp", headers={"Cache-Control": "private, no-store"})


@router.delete("/me/photo", status_code=204)
async def delete_photo(request: Request):
    user = await account_of(request)
    await photos_service.delete(user["_id"])
    return Response(status_code=204)
