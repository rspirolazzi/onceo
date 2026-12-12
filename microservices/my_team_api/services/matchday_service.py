"""A team's points by matchday, read from its history (spec 005 FR-010, spec 006 R8)."""
from game_calendar import Calendar
from mongo import MongoDB
from .history_service import HistoryService, lineup_at
from .squad_service import position_of


class MatchdayService:
    def __init__(self):
        self.db = MongoDB.get_database()
        self.history = HistoryService()

    async def points(self, team: dict, calendar: Calendar) -> dict:
        self.history.db = self.db
        entries = await self.history.entries(team["_id"], calendar)
        by_matchday: dict[str, list] = {}
        for entry in entries:
            by_matchday.setdefault(entry["matchday"], []).append(entry)
        lineups = team.get("lineups") or []
        ids = sorted({player for entry in lineups for player in entry.get("squad") or []})
        players = {p["id"]: p async for p in self.db["players"].find({"id": {"$in": ids}}, {"id": 1, "name": 1, "statistics": 1})}

        matchdays = []
        for matchday in calendar.matchdays:
            if not any(m.kickoff <= calendar.now for m in matchday.matches):
                continue
            saved = by_matchday.get(matchday.name, [])
            scored: dict[int, float] = {}
            for entry in saved:
                for player in entry["players"]:
                    scored[player["player_id"]] = scored.get(player["player_id"], 0) + player["points"]
            # What the screen shows: the team when the matchday started
            shown = lineup_at(lineups, matchday.start) or {"starters": [], "squad": []}
            matchdays.append({
                "name": matchday.name,
                "start": matchday.start.isoformat(),
                "points": round(sum(entry["total"] for entry in saved), 2),
                "players": [
                    {
                        "id": player,
                        "name": (players.get(player) or {}).get("name"),
                        "position": position_of(players.get(player) or {}),
                        "starter": player in shown["starters"],
                        "points": round(scored.get(player, 0), 2),
                    }
                    for player in shown["squad"]
                ],
            })
        matchdays.reverse()
        return {"total": round(sum(m["points"] for m in matchdays), 2), "matchdays": matchdays}
