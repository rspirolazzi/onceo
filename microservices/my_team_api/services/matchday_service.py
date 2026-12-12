"""A team's points by matchday: each one counts only who were starters when it started (spec 005, R3-R6)."""
from datetime import datetime, timezone

from game_calendar import Calendar, utc
from mongo import MongoDB
from .squad_service import position_of


def lineup_at(lineups: list, moment: datetime):
    """The last lineup saved at or before the moment, or None if the team did not exist yet."""
    current = None
    for entry in lineups:
        if utc(entry["at"]) <= moment:
            current = entry
    return current


class MatchdayService:
    def __init__(self):
        self.db = MongoDB.get_database()

    async def points(self, team: dict, calendar: Calendar) -> dict:
        lineups = sorted(team.get("lineups") or [], key=lambda entry: utc(entry["at"]))
        ids = sorted({player for entry in lineups for player in entry["squad"]})
        scores = {s["_id"]: s.get("by_fixture") or {}
                  async for s in self.db["player_scores"].find({"_id": {"$in": ids}}, {"by_fixture": 1})}
        players = {p["id"]: p async for p in self.db["players"].find({"id": {"$in": ids}}, {"id": 1, "name": 1, "statistics": 1})}
        score = lambda player, match: float(scores.get(player, {}).get(str(match.id), 0) or 0)

        matchdays = []
        for matchday in calendar.matchdays:
            played = [m for m in matchday.matches if m.kickoff <= calendar.now]
            if not played:
                continue
            points = 0.0
            for match in played:
                entry = lineup_at(lineups, match.moment)
                if entry:
                    points += sum(score(player, match) for player in entry["starters"])
            # What the screen shows: the team when the matchday started
            shown = lineup_at(lineups, matchday.start) or {"starters": [], "squad": []}
            matchdays.append({
                "name": matchday.name,
                "start": matchday.start.isoformat(),
                "points": round(points, 2),
                "players": [
                    {
                        "id": player,
                        "name": (players.get(player) or {}).get("name"),
                        "position": position_of(players.get(player) or {}),
                        "starter": player in shown["starters"],
                        "points": round(sum(score(player, m) for m in played), 2),
                    }
                    for player in shown["squad"]
                ],
            })
        matchdays.reverse()
        return {"total": round(sum(m["points"] for m in matchdays), 2), "matchdays": matchdays}
