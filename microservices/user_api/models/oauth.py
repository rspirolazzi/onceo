from pydantic import BaseModel

class OAuthSyncRequest(BaseModel):
    email: str
    name: str
    provider: str
    id: str
    image: str
