from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from services.users_service import UserService
from pydantic import BaseModel
from config import get_config
from models.oauth import OAuthSyncRequest  # Updated import

config = get_config()

router = APIRouter()
user_service = UserService()
security = HTTPBearer()

class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str

class PasswordRecoveryRequest(BaseModel):
    email: str

class OAuthLoginRequest(BaseModel):
    token: str

@router.post("/login")
async def login(request: LoginRequest):
    user = await user_service.login(request.email, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful", "user": user}

@router.post("/login/google")
async def login_with_google(request: OAuthLoginRequest):
    user = await user_service.login_with_google(request.token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid Google token")
    return {"message": "Login successful", "user": user}

@router.post("/login/facebook")
async def login_with_facebook(request: OAuthLoginRequest):
    user = await user_service.login_with_facebook(request.token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid Facebook token")
    return {"message": "Login successful", "user": user}

@router.post("/register")
async def register(request: RegisterRequest):
    user = await user_service.register(request.email, request.password, request.name)
    if not user:
        raise HTTPException(status_code=400, detail="Registration failed")
    return {"message": "Registration successful", "user": user}

@router.post("/recover-password")
async def recover_password(request: PasswordRecoveryRequest):
    success = await user_service.recover_password(request.email)
    if not success:
        raise HTTPException(status_code=400, detail="Password recovery failed")
    return {"message": "Password recovery email sent"}

@router.post("/oauth")
async def sync_oauth_user(
    data: OAuthSyncRequest,  # Request body
    request: Request,  # Include the Request object
):
    try:
        # Decode and validate the token
        payload = request.state.user
        if payload["email"] != data.email and payload['id']!= data.id:
            raise HTTPException(status_code=403, detail="Invalid token payload")
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Access request.state.user
    user = request.state.user
    print("Decoded user:", data)

    # Call the service to sync the OAuth user
    synced_user = await user_service.sync_oauth_user(data)
    if not synced_user:
        raise HTTPException(status_code=400, detail="Failed to sync OAuth user")
    return {"message": "User synced successfully", "user": synced_user}

@router.delete("/oauth")
async def disconnect_oauth_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # Decode and validate the token
        payload = jwt.decode(
            credentials.credentials,
            config["secrets"]["NEXTAUTH_SECRET"],  # Use the same secret key as NextAuth
            algorithms=["HS256"]
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    await user_service.disconnect_oauth_user(payload["email"])
    return {"message": "OAuth user disconnected successfully"}