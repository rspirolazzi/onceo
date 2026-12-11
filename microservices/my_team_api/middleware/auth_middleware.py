from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
import jwt
from bson import ObjectId
from config import get_config

config = get_config()

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, protected_uris: list):
        super().__init__(app)
        self.protected_uris = protected_uris

    async def dispatch(self, request: Request, call_next):
        # Check if the request URI is in the protected URIs
        if any(request.url.path.startswith(uri) for uri in self.protected_uris):
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return JSONResponse({"detail": "Authorization header missing or invalid"}, status_code=401)

            token = auth_header.split("Bearer ")[1]
            try:
                # Decode the JWT
                payload = jwt.decode(token, config["secrets"]["NEXTAUTH_SECRET"], algorithms=["HS256"])
                if not ObjectId.is_valid(str(payload.get("_id", ""))):
                    return JSONResponse({"detail": "Invalid token"}, status_code=401)
                # Without the current terms accepted, teams cannot be created or changed (FR-005).
                # Deleting all of them is still allowed: whoever rejects new terms can delete the account.
                deleting_all = request.method == "DELETE" and request.url.path.rstrip("/") == "/teams"
                if payload.get("accepted") is not True and not deleting_all:
                    return JSONResponse({"detail": "Aceptá los términos vigentes para usar tus equipos"}, status_code=403)
                request.state.user = payload  # Attach the decoded payload to the request state
            except jwt.ExpiredSignatureError:
                return JSONResponse({"detail": "Token expired"}, status_code=401)
            except jwt.InvalidTokenError:
                return JSONResponse({"detail": "Invalid token"}, status_code=401)

        # Proceed to the next middleware or route handler
        response = await call_next(request)
        return response
