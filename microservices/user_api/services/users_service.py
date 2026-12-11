from datetime import datetime, timezone

from bson import ObjectId
from mongo import MongoDB
from services.base_service import Service

# The only fields an account keeps (constitution IX, FR-008). Photos live in their own collection.
FIELDS = ("_id", "provider", "id", "email", "name", "age", "acceptances", "created_at", "updated_at")


def now():
    return datetime.now(timezone.utc)


class UserService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.users = self.db["users"]
        self.photos = self.db["photos"]

    async def find_by_login(self, provider: str, login_id: str):
        """The account of a Google login, or None if it was never created."""
        return await self.users.find_one({"provider": provider, "id": login_id})

    async def create_or_complete(self, login: dict, name: str, age: int, version: str):
        """Create the account, or complete one made before the terms existed, keeping its _id and teams."""
        acceptance = {"version": version, "accepted_at": now()}
        existing = await self.find_by_login(login["provider"], login["id"])
        if existing:
            await self.users.update_one(
                {"_id": existing["_id"]},
                {"$set": {"name": name, "age": age, "updated_at": now()}, "$push": {"acceptances": acceptance}},
            )
            return await self.users.find_one({"_id": existing["_id"]}), False
        user = {
            "provider": login["provider"], "id": login["id"], "email": login["email"],
            "name": name, "age": age, "acceptances": [acceptance], "created_at": now(), "updated_at": now(),
        }
        result = await self.users.insert_one(user)
        user["_id"] = result.inserted_id
        return user, True

    async def update_profile(self, user_id: ObjectId, changes: dict):
        await self.users.update_one({"_id": user_id}, {"$set": {**changes, "updated_at": now()}})
        return await self.users.find_one({"_id": user_id})

    async def accept(self, user_id: ObjectId, version: str):
        await self.users.update_one(
            {"_id": user_id},
            {"$push": {"acceptances": {"version": version, "accepted_at": now()}}, "$set": {"updated_at": now()}},
        )
        return await self.users.find_one({"_id": user_id})

    async def delete(self, user_id: ObjectId):
        """The account and its photo. Teams are deleted before, by my_team_api."""
        await self.photos.delete_one({"_id": user_id})
        await self.users.delete_one({"_id": user_id})

    async def has_photo(self, user_id: ObjectId):
        return await self.photos.count_documents({"_id": user_id}, limit=1) > 0

    @staticmethod
    def current_acceptance(user: dict):
        acceptances = user.get("acceptances") or []
        return acceptances[-1] if acceptances else None

    def public(self, user: dict, version: str, has_photo: bool = False):
        """Everything the owner can see about their account."""
        acceptance = self.current_acceptance(user)
        data = {key: user[key] for key in FIELDS if key in user and key != "acceptances"}
        data["_id"] = str(user["_id"])
        data["acceptance"] = acceptance
        data["accepted"] = bool(acceptance and acceptance["version"] == version)
        data["has_photo"] = has_photo
        return data
