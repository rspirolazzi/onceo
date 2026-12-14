"""What each team scored in each match, kept for statistics (spec 006, research R7 and R8).

Each document is rewritten whole from teams.lineups and player_scores.by_fixture, so processing again
or in another order gives the same history. A later change of the team never touches it: the lineup of
a past moment does not change.
"""
from datetime import datetime, timezone

from bson import ObjectId

from game_calendar import Calendar, utc
from mongo import MongoDB


def naive(moment: datetime) -> datetime:
    return moment.astimezone(timezone.utc).replace(tzinfo=None)


def lineup_at(lineups: list, moment: datetime):
    """The last lineup saved at or before the moment, or None if the team did not exist yet."""
    current = None
    for entry in sorted(lineups or [], key=lambda e: utc(e["at"])):
        if utc(entry["at"]) <= moment:
            current = entry
    return current


def history_id(team_id, fixture_id) -> str:
    return f"{team_id}:{fixture_id}"


class HistoryService:
    def __init__(self):
        self.db = MongoDB.get_database()

    @property
    def collection(self):
        return self.db["team_match_points"]

    async def scores(self, player_ids) -> dict:
        """Points of each player in each match: {player: {fixture_id: points}}."""
        return {s["_id"]: s.get("by_fixture") or {}
                async for s in self.db["player_scores"].find({"_id": {"$in": list(player_ids)}}, {"by_fixture": 1})}

    async def refresh_team(self, team: dict, fixture_ids, calendar: Calendar) -> int:
        """Rewrites the team's history in those matches. Returns how many documents it keeps."""
        lineups = team.get("lineups") or []
        if not lineups or not calendar.league:
            return 0
        scores = await self.scores({p for entry in lineups for p in entry.get("squad") or []})
        index = calendar.matches()
        kept = 0
        for fixture_id in fixture_ids:
            found = index.get(int(fixture_id))
            key = history_id(team["_id"], fixture_id)
            if not found or found[1].kickoff > calendar.now:
                continue
            matchday, match = found
            lineup = lineup_at(lineups, match.moment)
            points = {p: float(scores.get(p, {})[str(match.id)])
                      for p in (lineup or {}).get("squad") or [] if str(match.id) in scores.get(p, {})}
            if not points:
                await self.collection.delete_one({"_id": key})
                continue
            starters = set(lineup.get("starters") or [])
            players = [{"player_id": p, "starter": p in starters, "points": round(v, 2)} for p, v in points.items()]
            await self.collection.replace_one({"_id": key}, {
                "_id": key, "team_id": team["_id"], "user_id": team.get("user_id"),
                "league_id": calendar.league.id, "season": calendar.league.season,
                "fixture_id": match.id, "matchday": matchday.name, "matchday_start": naive(matchday.start),
                "kickoff": naive(match.kickoff), "lineup_at": naive(match.moment), "players": players,
                "total": round(sum(p["points"] for p in players if p["starter"]), 2),
                "updated_at": naive(datetime.now(timezone.utc)),
            }, upsert=True)
            kept += 1
        return kept

    async def refresh_player(self, player_id: int, fixture_ids, calendar: Calendar) -> int:
        """After a player's points change: the teams that ever had that player, in those matches."""
        kept = 0
        async for team in self.db["teams"].find({"lineups.squad": int(player_id)}, {"lineups": 1, "user_id": 1}):
            kept += await self.refresh_team(team, fixture_ids, calendar)
        return kept

    async def refresh_all(self, calendar: Calendar) -> int:
        """Every team in every match already started. Used on startup (FR-025)."""
        started = [m.id for d in calendar.matchdays for m in d.matches if m.kickoff <= calendar.now]
        kept = 0
        async for team in self.db["teams"].find({"lineups": {"$exists": True}}, {"lineups": 1, "user_id": 1}):
            kept += await self.refresh_team(team, started, calendar)
        return kept

    async def delete_team(self, team_id) -> None:
        await self.collection.delete_many({"team_id": ObjectId(str(team_id))})

    async def delete_user(self, user_id) -> None:
        await self.collection.delete_many({"user_id": user_id})

    async def entries(self, team_id, calendar: Calendar) -> list:
        """The team's history in matches already started."""
        return await self.collection.find(
            {"team_id": ObjectId(str(team_id)), "kickoff": {"$lte": naive(calendar.now)}}
        ).to_list(None)

    async def totals(self, team_ids, calendar: Calendar) -> dict:
        """Total of each team: the sum of its history (FR-016)."""
        totals = {str(t): 0.0 for t in team_ids}
        async for entry in self.collection.find(
            {"team_id": {"$in": [ObjectId(str(t)) for t in team_ids]}, "kickoff": {"$lte": naive(calendar.now)}},
            {"team_id": 1, "total": 1},
        ):
            totals[str(entry["team_id"])] += entry.get("total", 0)
        return {team: round(total, 2) for team, total in totals.items()}
