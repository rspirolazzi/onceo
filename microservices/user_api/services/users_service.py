from mongo import MongoDB
from passlib.context import CryptContext
from oauthlib.oauth2 import WebApplicationClient
import requests
from models.oauth import OAuthSyncRequest  # Updated import
from services.base_service import Service

class UserService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.users = self.db["users"]
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.google_client = WebApplicationClient("GOOGLE_CLIENT_ID")  # Replace with actual client ID
        self.facebook_client = WebApplicationClient("FACEBOOK_CLIENT_ID")  # Replace with actual client ID

    async def login(self, email: str, password: str):
        user = await self.users.find_one({"email": email})
        if user and self.pwd_context.verify(password, user["password"]):
            return {"email": user["email"], "name": user["name"]}
        return None

    async def login_with_google(self, token: str):
        user_info = self._get_google_user_info(token)
        if not user_info:
            return None
        return await self._find_or_create_user(user_info["email"], user_info["name"])

    async def login_with_facebook(self, token: str):
        user_info = self._get_facebook_user_info(token)
        if not user_info:
            return None
        return await self._find_or_create_user(user_info["email"], user_info["name"])

    async def register(self, email: str, password: str, name: str):
        hashed_password = self.pwd_context.hash(password)
        user = {"email": email, "password": hashed_password, "name": name}
        result = await self.users.insert_one(user)
        return {"id": str(result.inserted_id), "email": email, "name": name}

    async def sync_oauth_user(self, data: OAuthSyncRequest):
        data_dict = data.dict()  # Convert Pydantic model to dictionary
        user = await self.users.find_one({"id": data_dict["id"], "provider": data_dict["provider"]})
        if not user:
            # Create a new user if it doesn't exist
            user = {**data_dict, "password": None}
            result = await self.users.insert_one(user)
            user["_id"] = result.inserted_id  # Add the inserted ID to the user object
        else:
            # Update the existing user with the provider
            await self.users.update_one(
                {"id": data_dict["id"], "provider": data_dict["provider"]},
                {"$set": data_dict}
            )
        return self.serialize(user)

    async def _find_or_create_user(self, email: str, name: str):
        user = await self.users.find_one({"email": email})
        if not user:
            user = {"email": email, "name": name, "password": None}
            await self.users.insert_one(user)
        return {"email": user["email"], "name": user["name"]}

    def _get_google_user_info(self, token: str):
        response = requests.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {token}"}
        )
        if response.status_code == 200:
            return response.json()
        return None

    def _get_facebook_user_info(self, token: str):
        response = requests.get(
            f"https://graph.facebook.com/me?fields=id,name,email&access_token={token}"
        )
        if response.status_code == 200:
            return response.json()
        return None
