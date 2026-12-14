"""The league calendar: matchdays, when the squad and the starters close, and the messages about it.

Principle VII of the constitution, spec 005 (research R2, R9) and spec 006 (research R4, R5). Every time is an aware UTC
datetime; messages show it in the league's time zone.
"""
import re
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc
DEFAULT_ZONE = "America/Argentina/Buenos_Aires"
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
    """The league in play, from my_onceo.leagues (spec 006, research R1)."""
    id: int
    season: int
    zone: ZoneInfo
    starts_at: datetime
    ends_at: datetime
    squad_lock_days: int = 0
    starters_lock_hours: float = 0
    breaks: list = field(default_factory=list)
    match_minutes: int = 120

    @property
    def key(self) -> str:
        return f"{self.id}-{self.season}"

    @property
    def squad_closes_at(self) -> datetime:
        return self.starts_at - timedelta(days=self.squad_lock_days)

    @property
    def starters_lock(self) -> timedelta:
        return timedelta(hours=self.starters_lock_hours)


def _local_time(value, zone, what):
    """A time written in the league's zone, or a datetime: naive ones come from MongoDB and are UTC."""
    if isinstance(value, datetime):
        return utc(value)
    try:
        moment = datetime.fromisoformat(str(value).strip())
    except ValueError:
        raise CalendarConfigError(f"{what}: «{value}» no es una fecha y hora (por ejemplo 2023-08-01 00:00)")
    return (moment if moment.tzinfo else moment.replace(tzinfo=zone)).astimezone(UTC)


def _number(value, what, integer=False):
    try:
        number = int(value) if integer else float(value)
    except (TypeError, ValueError):
        raise CalendarConfigError(f"{what}: «{value}» no es un número")
    if integer and float(value) != number:
        raise CalendarConfigError(f"{what}: tiene que ser un número entero")
    if number < 0:
        raise CalendarConfigError(f"{what}: no puede ser negativo")
    return number


def load_league(document: dict) -> League:
    """Checks a league document (data-model.md). Rejects one that cannot work, saying why."""
    if not isinstance(document, dict):
        raise CalendarConfigError("La liga no tiene datos")
    for name in ("league_id", "season"):
        if document.get(name) in (None, ""):
            raise CalendarConfigError(f"Falta {name} en la liga")
    league_id, season = int(document["league_id"]), int(document["season"])
    what = f"Liga {league_id}-{season}"
    try:
        zone = ZoneInfo(str(document.get("timezone") or ""))
    except (ZoneInfoNotFoundError, ValueError):
        raise CalendarConfigError(f"{what}: la zona horaria «{document.get('timezone')}» no existe")
    for name in ("starts_at", "ends_at"):
        if document.get(name) in (None, ""):
            raise CalendarConfigError(f"{what}: falta {'el inicio' if name == 'starts_at' else 'el final'}")
    starts_at = _local_time(document["starts_at"], zone, f"{what}, inicio")
    ends_at = _local_time(document["ends_at"], zone, f"{what}, final")
    if ends_at <= starts_at:
        raise CalendarConfigError(f"{what}: el final es anterior al inicio")
    days = _number(document.get("squad_lock_days", 0), f"{what}, días de cierre del plantel", integer=True)
    hours = _number(document.get("starters_lock_hours", 0), f"{what}, horas de cierre de los titulares")
    minutes = _number(document.get("match_minutes", 120), f"{what}, minutos por partido", integer=True)
    if minutes == 0:
        raise CalendarConfigError(f"{what}, minutos por partido: tiene que ser mayor que 0")

    breaks = []
    for number, period in enumerate(document.get("breaks") or [], start=1):
        name = f"{what}, receso {number}"
        if not isinstance(period, dict) or "start" not in period or "end" not in period:
            raise CalendarConfigError(f"{name}: necesita inicio y fin")
        start, end = _local_time(period["start"], zone, name), _local_time(period["end"], zone, name)
        if end <= start:
            raise CalendarConfigError(f"{name}: termina antes de empezar")
        if start < starts_at or end > ends_at:
            raise CalendarConfigError(f"{name}: cae fuera de la liga")
        breaks.append(Period(start, end))
    breaks.sort(key=lambda p: p.start)
    for before, after in zip(breaks, breaks[1:]):
        if after.start < before.end:
            raise CalendarConfigError(f"{what}: dos recesos se superponen")
    return League(league_id, season, zone, starts_at, ends_at, days, hours, breaks, minutes)


def break_clash(period: Period, matchdays: list):
    """The first matchday with matches inside the break, or None."""
    for matchday in matchdays:
        if any(period.start <= m.kickoff < period.end for m in matchday.matches if m.firm):
            return matchday
        if matchday.start < period.end and matchday.end > period.start:
            return matchday
    return None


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
    """Squad and starters locks at self.now (spec 006, research R4 and R5)."""

    def __init__(self, league: League | None, fixtures, now: datetime):
        self.league = league
        self.now = now
        self.zone = league.zone if league else ZoneInfo(DEFAULT_ZONE)
        self.matchdays = build_matchdays(fixtures, league.match_minutes) if league else []
        self.warnings = []
        self.breaks = []
        for period in league.breaks if league else []:
            # A break with matches cannot open the squad (FR-003)
            clash = break_clash(period, self.matchdays)
            if clash:
                self.warnings.append(f"El receso del {self.when(period.start)} al {self.when(period.end)} "
                                     f"tiene partidos de la {clash.name} y no se usa")
            else:
                self.breaks.append(period)

    def when(self, moment: datetime) -> str:
        return when(moment, self.zone)

    # Matchdays

    def playing(self):
        """The matchday being played now, if any."""
        return next((m for m in self.matchdays if m.start <= self.now < m.end), None)

    def next_matchday(self):
        return next((m for m in self.matchdays if m.start > self.now), None)

    def matches(self) -> dict:
        """Each match by id, with its matchday."""
        return {match.id: (matchday, match) for matchday in self.matchdays for match in matchday.matches}

    # Starters: closed from each matchday's start minus the hours until it ends

    def _starters_windows(self):
        lock = self.league.starters_lock if self.league else timedelta(0)
        return [(m.start - lock, m.end, m) for m in self.matchdays]

    def starters_closed_by(self):
        """The matchday that keeps the starters closed now, or None."""
        return next((m for start, end, m in self._starters_windows() if start <= self.now < end), None)

    def starters_opens_at(self):
        windows = self._starters_windows()
        if not any(start <= self.now < end for start, end, _ in windows):
            return None
        end = max(e for s, e, _ in windows if s <= self.now < e)
        # Windows that follow each other without a gap stay closed
        changed = True
        while changed:
            changed = False
            for start, finish, _ in windows:
                if start <= end < finish:
                    end, changed = finish, True
        return end

    def starters_closes_at(self):
        if self.starters_closed_by():
            return None
        return min((start for start, _, _ in self._starters_windows() if start > self.now), default=None)

    def starters_problem(self):
        matchday = self.starters_closed_by()
        if not matchday:
            return None
        reason = (f"mientras se juega la {matchday.name}" if matchday.start <= self.now
                  else f"porque falta poco para la {matchday.name}")
        return f"Los titulares están cerrados {reason}. Vas a poder cambiarlos desde el {self.when(self.starters_opens_at())}."

    def starters_message(self):
        problem = self.starters_problem()
        if problem:
            return problem
        closes = self.starters_closes_at()
        following = self.next_matchday()
        if closes and following:
            return f"Podés cambiar tus titulares hasta el {self.when(closes)}, antes de la {following.name}."
        return "Podés cambiar tus titulares. Todavía no hay próximas fechas cargadas."

    # Squad: closed from the league's start minus the days until its end, except in breaks

    def in_break(self):
        return next((p for p in self.breaks if p.start <= self.now < p.end), None)

    def squad_closed(self) -> bool:
        league = self.league
        if not league or not (league.squad_closes_at <= self.now < league.ends_at):
            return False
        return self.in_break() is None

    def squad_opens_at(self):
        if not self.squad_closed():
            return None
        following = next((p for p in self.breaks if p.start > self.now), None)
        return following.start if following else self.league.ends_at

    def squad_closes_at(self):
        league = self.league
        if not league or self.squad_closed() or self.now >= league.ends_at:
            return None
        current = self.in_break()
        return current.end if current else league.squad_closes_at

    def late_squad_until(self):
        """Until when a team created with the squad closed can choose its players (research R4)."""
        return self.starters_closes_at() or (self.league.ends_at if self.league else None)

    def squad_problem(self, team: dict | None = None):
        if not self.squad_closed():
            return None
        until = (team or {}).get("squad_open_until")
        if until and self.now < utc(until):
            return None
        opens = self.squad_opens_at()
        moment = "en el receso" if opens < self.league.ends_at else "cuando termine la liga"
        return (f"El plantel está cerrado mientras se juega la liga. "
                f"Vas a poder cambiarlo desde el {self.when(opens)}, {moment}.")

    def squad_message(self, team: dict | None = None):
        problem = self.squad_problem(team)
        if problem:
            return problem
        until = (team or {}).get("squad_open_until")
        if self.squad_closed() and until:
            return f"Podés elegir el plantel de este equipo hasta el {self.when(utc(until))}. Después queda fijo."
        closes = self.squad_closes_at()
        if closes:
            return f"Podés cambiar el plantel hasta el {self.when(closes)}. Después queda fijo mientras se juega la liga."
        return "Podés cambiar el plantel."

    # Teams

    def create_problem(self, has_teams: bool):
        """Why a team cannot be created now, or None (FR-008)."""
        if not self.squad_closed():
            return None
        if has_teams:
            return (f"Los equipos nuevos se crean cuando el plantel está abierto. "
                    f"Vas a poder desde el {self.when(self.squad_opens_at())}.")
        matchday = self.starters_closed_by()
        if matchday:
            return (f"Ahora se está por jugar o se está jugando la {matchday.name}. "
                    f"Vas a poder crear tu equipo desde el {self.when(self.starters_opens_at())}.")
        return None

    def status(self, has_teams: bool, team: dict | None = None) -> dict:
        iso = lambda moment: moment.isoformat() if moment else None
        league, playing, following = self.league, self.playing(), self.next_matchday()
        create_problem = self.create_problem(has_teams)
        squad_problem = self.squad_problem(team)
        return {
            "now": iso(self.now),
            "timezone": self.zone.key,
            "league": {
                "id": league.id, "season": league.season, "start": iso(league.starts_at), "end": iso(league.ends_at),
                "squad_lock_days": league.squad_lock_days, "starters_lock_hours": league.starters_lock_hours,
                "breaks": [{"start": iso(p.start), "end": iso(p.end)} for p in self.breaks],
            } if league else None,
            "current": {"name": playing.name, "start": iso(playing.start), "end": iso(playing.end)} if playing else None,
            "next": {"name": following.name, "start": iso(following.start),
                     "starters_close_at": iso(following.start - league.starters_lock)} if following else None,
            "squad": {
                "open": squad_problem is None,
                "closes_at": iso(utc(team["squad_open_until"])) if squad_problem is None and self.squad_closed()
                and (team or {}).get("squad_open_until") else iso(self.squad_closes_at()),
                "opens_at": iso(self.squad_opens_at()) if squad_problem else None,
                "message": self.squad_message(team),
            },
            "starters": {
                "open": self.starters_closed_by() is None,
                "closes_at": iso(self.starters_closes_at()),
                "opens_at": iso(self.starters_opens_at()),
                "message": self.starters_message(),
            },
            "can_create_team": create_problem is None,
            "create_message": create_problem,
            "warnings": self.warnings,
        }
