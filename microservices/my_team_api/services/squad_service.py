"""A team's squad, kept inside the team document so it is replaced whole or not at all (research R1).

Rules of the constitution, principle VII: up to 15 players (3, 4, 4, 4 by position) and up to 11 starters
(1, 4, 4, 4). Only the player ids of a request are used: position and points come from the system.
"""
from bson import ObjectId

from mongo import MongoDB
from .base_service import Service
from .calendar_service import CalendarService

MAX_SQUAD = 15
MAX_STARTERS = 11
SQUAD_LIMITS = {"Goalkeeper": 3, "Defender": 4, "Midfielder": 4, "Attacker": 4}
STARTER_LIMITS = {"Goalkeeper": 1, "Defender": 4, "Midfielder": 4, "Attacker": 4}
SQUAD_NAMES = {"Goalkeeper": "arqueros", "Defender": "defensores", "Midfielder": "mediocampistas", "Attacker": "delanteros"}
STARTER_NAMES = {
    "Goalkeeper": "1 arquero titular", "Defender": "4 defensores titulares",
    "Midfielder": "4 mediocampistas titulares", "Attacker": "4 delanteros titulares",
}


class SquadError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def position_of(player: dict):
    statistics = player.get("statistics") or [{}]
    return ((statistics[0] or {}).get("games") or {}).get("position")


def player_ids(body) -> list[int]:
    """The ids of a save request: a list of players or of ids. Everything else is ignored."""
    if not isinstance(body, list):
        raise SquadError(422, "El plantel tiene que ser una lista de jugadores")
    ids = []
    for item in body:
        value = item.get("id") if isinstance(item, dict) else item
        if isinstance(value, str) and value.isdigit():
            value = int(value)
        if not isinstance(value, int) or isinstance(value, bool):
            raise SquadError(422, "Hay un jugador que no existe")
        ids.append(value)
    return ids


def lineup(squad: list, at) -> dict:
    """The team at a moment: its starters and squad (spec 005, research R3)."""
    return {"at": at.replace(tzinfo=None), "starters": [p["player_id"] for p in squad if p.get("starter")],
            "squad": [p["player_id"] for p in squad]}


class SquadService(Service):
    def __init__(self):
        self.db = MongoDB.get_database()
        self.calendar = CalendarService()

    async def ensure_squad_open(self, team: dict):
        """The squad stays fixed while the league is played (spec 006), also for requests that skip the screen."""
        calendar = await self.calendar.calendar()
        problem = calendar.squad_problem(team)
        if problem:
            raise SquadError(423, problem)
        return calendar.now

    async def ensure_starters_open(self):
        """Starters close some hours before each matchday until it ends (spec 006)."""
        calendar = await self.calendar.calendar()
        problem = calendar.starters_problem()
        if problem:
            raise SquadError(423, problem)
        return calendar.now

    async def players_by_id(self, ids):
        return {player["id"]: player async for player in self.db["players"].find({"id": {"$in": list(ids)}})}

    async def read(self, team: dict) -> list[dict]:
        """The squad with each player's data and the points shared by every team (research R2)."""
        squad = team.get("squad") or []
        ids = [place["player_id"] for place in squad]
        players = await self.players_by_id(ids)
        scores = {score["_id"]: score async for score in self.db["player_scores"].find({"_id": {"$in": ids}})}
        result = []
        for place in squad:
            # A player no longer in the league data keeps its place and points
            player = self.serialize(dict(players.get(place["player_id"]) or {"id": place["player_id"]}))
            score = scores.get(place["player_id"]) or {}
            player.update({
                "starter": bool(place.get("starter")),
                "current_score": score.get("current_score", 0),
                "games_played": score.get("games_played", 0),
            })
            result.append(player)
        return result

    async def save(self, team: dict, body) -> dict:
        """Replaces the whole squad with one write. Starters that stay keep being starters."""
        ids = player_ids(body)
        current = [place["player_id"] for place in team.get("squad") or []]
        if sorted(ids) == sorted(current):
            # Same players: nothing changes, even with everything closed (research R6)
            return team
        now = await self.ensure_squad_open(team)
        if len(ids) != len(set(ids)):
            raise SquadError(422, "Un jugador está repetido en el plantel")
        if len(ids) > MAX_SQUAD:
            raise SquadError(422, f"El plantel puede tener hasta {MAX_SQUAD} jugadores")
        players = await self.players_by_id(ids)
        if len(players) != len(ids):
            raise SquadError(422, "Hay un jugador que no existe")
        for position, limit in SQUAD_LIMITS.items():
            if sum(position_of(players[i]) == position for i in ids) > limit:
                raise SquadError(422, f"El plantel puede tener hasta {limit} {SQUAD_NAMES[position]}")

        starters = {place["player_id"] for place in team.get("squad") or [] if place.get("starter")}
        squad = [{"player_id": i, "starter": i in starters} for i in ids]
        await self.db["teams"].update_one(
            {"_id": ObjectId(team["_id"])},
            {"$set": {"squad": squad}, "$inc": {"squad_version": 1}, "$push": {"lineups": lineup(squad, now)}},
        )
        return await self.db["teams"].find_one({"_id": ObjectId(team["_id"])})

    async def set_starter(self, team: dict, player_id: int, starter: bool) -> dict:
        now = await self.ensure_starters_open()
        squad = [dict(place) for place in team.get("squad") or []]
        place = next((p for p in squad if p["player_id"] == player_id), None)
        if place is None:
            raise SquadError(404, "El jugador no está en este equipo")
        if starter and not place.get("starter"):
            current = [p["player_id"] for p in squad if p.get("starter")]
            if len(current) >= MAX_STARTERS:
                raise SquadError(422, f"Ya tenés {MAX_STARTERS} titulares")
            players = await self.players_by_id(current + [player_id])
            position = position_of(players.get(player_id) or {})
            if position in STARTER_LIMITS:
                same = sum(position_of(players.get(i) or {}) == position for i in current)
                if same >= STARTER_LIMITS[position]:
                    raise SquadError(422, f"Ya tenés {STARTER_NAMES[position]}")
        place["starter"] = starter

        # Only if nobody changed the squad meanwhile (research R5)
        version = {"squad_version": team["squad_version"]} if "squad_version" in team else {"squad_version": {"$exists": False}}
        result = await self.db["teams"].update_one(
            {"_id": ObjectId(team["_id"]), **version},
            {"$set": {"squad": squad}, "$inc": {"squad_version": 1}, "$push": {"lineups": lineup(squad, now)}},
        )
        if not result.matched_count:
            raise SquadError(409, "Tu plantel cambió en otra pestaña. Lo volvimos a cargar")
        return await self.db["teams"].find_one({"_id": ObjectId(team["_id"])})
