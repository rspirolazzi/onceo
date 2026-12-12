"""The league calendar: building periods, matchdays, when changes close and the messages about it.

Principle VII of the constitution and spec 005 (research R2, R7, R8, R9). Every time is an aware UTC
datetime; messages show it in the league's time zone.
"""
import re
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc
# Matches without a firm time do not open or close a matchday
NOT_FIRM = {"TBD", "PST", "CANC", "ABD", "SUSP", "AWD", "WO"}
WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
ROUND_NAMES = [
    ("Quarter-finals", "Cuartos de final"), ("Semi-finals", "Semifinales"), ("Final", "Final"),
    ("Relegation Decider", "Desempate por el descenso"), ("Round of 16", "Octavos de final"),
]


class CalendarConfigError(Exception):
    """The league configuration cannot be used. The message says why."""


def utc(moment: datetime) -> datetime:
    """MongoDB returns naive UTC datetimes."""
    return moment.replace(tzinfo=UTC) if moment.tzinfo is None else moment.astimezone(UTC)


def round_name(round_label: str) -> str:
    number = re.search(r"-\s*(\d+)\s*$", round_label or "")
    if number:
        return f"Fecha {number.group(1)}"
    for english, spanish in ROUND_NAMES:
        if english in (round_label or ""):
            return spanish
    return round_label or "Fecha"


def when(moment: datetime, zone: ZoneInfo) -> str:
    local = moment.astimezone(zone)
    return f"{WEEKDAYS[local.weekday()]} {local.day}/{local.month} a las {local:%H:%M}"


# Configuration


@dataclass
class Period:
    start: datetime
    end: datetime


@dataclass
class League:
    id: int
    season: int
    zone: ZoneInfo
    match_minutes: int
    periods: list


def _local_time(value, zone, what):
    try:
        moment = value if isinstance(value, datetime) else datetime.fromisoformat(str(value))
    except ValueError:
        raise CalendarConfigError(f"{what}: «{value}» no es una fecha y hora (por ejemplo 2023-08-01 00:00)")
    return (moment if moment.tzinfo else moment.replace(tzinfo=zone)).astimezone(UTC)


def load_league(game: dict) -> League:
    """The league in play, from game in settings.yml. Rejects a configuration that cannot work."""
    if not isinstance(game, dict) or "league" not in game:
        raise CalendarConfigError("Falta game.league en settings.yml")
    league_id = game["league"]
    leagues = game.get("leagues") or {}
    settings = leagues.get(league_id) or leagues.get(str(league_id))
    if not isinstance(settings, dict):
        raise CalendarConfigError(f"Falta la configuración de la liga {league_id} en game.leagues")
    try:
        zone = ZoneInfo(settings.get("timezone", ""))
    except (ZoneInfoNotFoundError, ValueError):
        raise CalendarConfigError(f"Liga {league_id}: la zona horaria «{settings.get('timezone')}» no existe")
    if "season" not in settings:
        raise CalendarConfigError(f"Liga {league_id}: falta season")

    periods = []
    for number, period in enumerate(settings.get("building_periods") or [], start=1):
        what = f"Liga {league_id}, período de armado {number}"
        if not isinstance(period, dict) or "start" not in period or "end" not in period:
            raise CalendarConfigError(f"{what}: necesita start y end")
        start, end = _local_time(period["start"], zone, what), _local_time(period["end"], zone, what)
        if end <= start:
            raise CalendarConfigError(f"{what}: termina antes de empezar")
        periods.append(Period(start, end))
    periods.sort(key=lambda p: p.start)
    for before, after in zip(periods, periods[1:]):
        if after.start < before.end:
            raise CalendarConfigError(f"Liga {league_id}: dos períodos de armado se superponen")
    return League(int(league_id), int(settings["season"]), zone, int(settings.get("match_minutes", 120)), periods)


# Clock


def simulated_now(value, nextauth_url, zone: ZoneInfo):
    """SIMULATED_NOW, only for a local installation (research R9)."""
    if not value:
        return None
    host = urlparse(nextauth_url or "").hostname
    if host not in ("localhost", "127.0.0.1"):
        raise CalendarConfigError("SIMULATED_NOW solo se puede usar en una instalación local (NEXTAUTH_URL con localhost)")
    return _local_time(value, zone, "SIMULATED_NOW")


class Clock:
    def __init__(self, fixed: datetime | None = None):
        self.fixed = fixed

    def now(self) -> datetime:
        return self.fixed or datetime.now(UTC)


# Matchdays


@dataclass
class Match:
    id: int
    kickoff: datetime
    firm: bool
    advanced: bool = False
    postponed: bool = False
    moment: datetime | None = None  # whose lineup counts for this match


@dataclass
class Matchday:
    round: str
    name: str
    start: datetime
    end: datetime
    matches: list = field(default_factory=list)


def build_matchdays(fixtures, match_minutes: int) -> list:
    """Groups the matches by round and finds when each matchday starts and ends (research R2)."""
    rounds: dict[str, list] = {}
    for fixture in fixtures:
        info = fixture.get("fixture") or {}
        if info.get("timestamp") is None:
            continue
        status = ((info.get("status") or {}).get("short")) or "NS"
        match = Match(int(info["id"]), datetime.fromtimestamp(int(info["timestamp"]), UTC), status not in NOT_FIRM)
        rounds.setdefault((fixture.get("league") or {}).get("round") or "", []).append(match)

    medians = {}
    for label, matches in rounds.items():
        firm = [m.kickoff.timestamp() for m in matches if m.firm]
        if firm:
            medians[label] = statistics.median(firm)
    ordered = sorted(medians, key=medians.get)

    result = []
    for index, label in enumerate(ordered):
        previous = medians[ordered[index - 1]] if index else float("-inf")
        following = medians[ordered[index + 1]] if index + 1 < len(ordered) else float("inf")
        matches = rounds[label]
        for match in matches:
            moment = match.kickoff.timestamp()
            match.advanced = match.firm and moment < previous
            match.postponed = match.firm and moment > following
        regular = [m for m in matches if m.firm and not m.advanced and not m.postponed] or [m for m in matches if m.firm]
        start = min(m.kickoff for m in regular)
        end = max(m.kickoff for m in regular) + timedelta(minutes=match_minutes)
        for match in matches:
            match.moment = match.kickoff if match.advanced else start
        result.append(Matchday(label, round_name(label), start, end, sorted(matches, key=lambda m: m.kickoff)))
    return sorted(result, key=lambda m: m.start)


class Calendar:
    def __init__(self, league: League, fixtures, now: datetime):
        self.league = league
        self.now = now
        self.matchdays = build_matchdays(fixtures, league.match_minutes)
        self.warnings = []
        self.periods = []
        for period in league.periods:
            # A building period cannot fall on matchdays (FR-002)
            clash = next((m for m in self.matchdays if m.start < period.end and m.end > period.start), None)
            if clash:
                self.warnings.append(
                    f"El período de armado del {when(period.start, league.zone)} al {when(period.end, league.zone)} "
                    f"se superpone con la {clash.name} y no se usa"
                )
            else:
                self.periods.append(period)

    # State at self.now

    def playing(self):
        """The matchday being played, if changes are closed."""
        return next((m for m in self.matchdays if m.start <= self.now < m.end), None)

    def reopens_at(self):
        playing = [m for m in self.matchdays if m.start <= self.now < m.end]
        if not playing:
            return None
        end = max(m.end for m in playing)
        # Matchdays that follow each other without a gap stay closed
        changed = True
        while changed:
            changed = False
            for matchday in self.matchdays:
                if matchday.start <= end < matchday.end:
                    end, changed = matchday.end, True
        return end

    def next_matchday(self):
        return next((m for m in self.matchdays if m.start > self.now), None)

    def building_period(self):
        return next((p for p in self.periods if p.start <= self.now < p.end), None)

    def next_building_period(self):
        return next((p for p in self.periods if p.start > self.now), None)

    # Rules

    def change_problem(self):
        """Why the squad or starters cannot change now, or None (FR-005, FR-007)."""
        playing = self.playing()
        if not playing:
            return None
        return (f"Los cambios están cerrados mientras se juega la {playing.name}. "
                f"Vas a poder hacerlos desde el {when(self.reopens_at(), self.league.zone)}.")

    def create_problem(self, has_teams: bool):
        """Why a team cannot be created now, or None (FR-004)."""
        if self.building_period():
            return None
        if has_teams:
            following = self.next_building_period()
            reopening = (f"El próximo abre el {when(following.start, self.league.zone)}."
                         if following else "Todavía no hay uno definido.")
            return f"Los equipos nuevos se arman en el período de armado. {reopening}"
        playing = self.playing()
        if playing:
            return (f"Ahora se está jugando la {playing.name}. "
                    f"Vas a poder crear tu equipo desde el {when(self.reopens_at(), self.league.zone)}.")
        return None

    def message(self):
        problem = self.change_problem()
        if problem:
            return problem
        following = self.next_matchday()
        if following:
            return (f"Podés hacer cambios hasta el {when(following.start, self.league.zone)}, "
                    f"cuando empieza la {following.name}.")
        return "Podés hacer cambios. Todavía no hay próximas fechas cargadas."

    def status(self, has_teams: bool) -> dict:
        iso = lambda moment: moment.isoformat() if moment else None
        playing, following = self.playing(), self.next_matchday()
        period, next_period = self.building_period(), self.next_building_period()
        create_problem = self.create_problem(has_teams)
        return {
            "now": iso(self.now),
            "timezone": self.league.zone.key,
            "changes_open": playing is None,
            "current": {"name": playing.name, "start": iso(playing.start), "end": iso(playing.end)} if playing else None,
            "next": {"name": following.name, "start": iso(following.start)} if following else None,
            "reopens_at": iso(self.reopens_at()),
            "building_period": {"start": iso(period.start), "end": iso(period.end)} if period else None,
            "next_building_period": {"start": iso(next_period.start), "end": iso(next_period.end)} if next_period else None,
            "can_create_team": create_problem is None,
            "create_message": create_problem,
            "message": self.message(),
            "warnings": self.warnings,
        }
