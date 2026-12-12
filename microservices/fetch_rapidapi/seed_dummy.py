"""
Carga los datos de ejemplo de dummy/ publicándolos en RabbitMQ, sin llamar a la API externa.

    python seed_dummy.py                carga inicial; si quedó incompleta, agrega solo lo que falta
    python seed_dummy.py --recalcular   borra los puntajes calculados y los vuelve a generar
"""
import json
import re
import sys
import time
from pathlib import Path

from config import config
from mongo import MongoDB
from publisher.fixtures import publish_fixtures_to_rabbitmq
from publisher.fixtures_players_statistics import publish_fixtures_players_statistics_to_rabbitmq
from publisher.players import publish_players_to_rabbitmq
from publisher.teams import publish_teams_to_rabbitmq
from rabbitmq import count_waiting

DUMMY = Path(__file__).parent / "dummy"
TIMEOUT = 180
STALLED = 30  # seconds without new scores


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def id_from(path):
    return int(re.search(r"(\d+)$", path.stem).group(1))


def wait_for(description, service, condition):
    deadline = time.time() + TIMEOUT
    while not condition():
        if time.time() > deadline:
            sys.exit(
                f"Carga incompleta: {service} no guardó {description}.\n"
                f"Revisá 'docker compose logs {service}', corregí el problema y volvé a ejecutar "
                "'docker compose up -d': se agrega solo lo que falta."
            )
        time.sleep(1)


class SampleData:
    """The files in dummy/ and how much of them is already in each database."""

    def __init__(self, client):
        self.league = client["onceo"]
        self.my_team = client["my_onceo"]
        self.rules = client["rules_onceo"]

        self.teams = load(DUMMY / "teams.json")
        self.players = []
        for path in DUMMY.glob("players_*.json"):
            for player in load(path):
                player["player"]["team_id"] = id_from(path)
                self.players.append(player)
        self.fixtures = sorted(load(DUMMY / "fixtures.json"), key=lambda f: f["fixture"]["timestamp"])
        # Same order as the matches: the player's score is a running total
        order = {f["fixture"]["id"]: i for i, f in enumerate(self.fixtures)}
        self.statistics = sorted(
            (
                {"fixture_id": id_from(path), "statistics": load(path)}
                for path in DUMMY.glob("fixtures_players_statistics_*.json")
            ),
            key=lambda s: order[s["fixture_id"]],
        )

        self.team_ids = {t["team"]["id"] for t in self.teams}
        self.player_ids = {p["player"]["id"] for p in self.players}
        self.fixture_ids = set(order)
        self.statistics_ids = {s["fixture_id"] for s in self.statistics}
        self.expected_scores = len({
            (player["player"]["id"], s["fixture_id"])
            for s in self.statistics for team in s["statistics"] for player in team["players"]
        })

    @staticmethod
    def has_all(collection, field, ids):
        return len(collection.distinct(field, {field: {"$in": list(ids)}})) == len(ids)

    def has_other_matches(self):
        """Real data was imported: the sample data must not be mixed with it."""
        return self.league["fixtures"].find_one({"fixture.id": {"$nin": list(self.fixture_ids)}}) is not None

    def has_teams(self):
        return self.has_all(self.league["teams"], "id", self.team_ids)

    def has_league_players(self):
        return self.has_all(self.league["players"], "id", self.player_ids)

    def has_my_team_players(self):
        return self.has_all(self.my_team["players"], "id", self.player_ids)

    def has_fixtures(self):
        return self.has_all(self.league["fixtures"], "fixture.id", self.fixture_ids)

    def has_my_team_fixtures(self):
        """my_team_api keeps the calendar (spec 005)."""
        return self.has_all(self.my_team["fixtures"], "fixture.id", self.fixture_ids)

    def count_statistics(self):
        return self.league["fixtures"].count_documents(
            {"fixture.id": {"$in": list(self.statistics_ids)}, "players_statistics": {"$exists": True}}
        )

    def count_scores(self):
        return self.rules["players_score_by_fixtures"].count_documents(
            {"fixture_id": {"$in": list(self.statistics_ids)}}
        )

    def has_scores(self):
        return self.count_scores() >= self.expected_scores and self.count_statistics() == len(self.statistics_ids)

    def delete_scores(self):
        self.rules["players_score_by_fixtures"].delete_many({})
        self.rules["players_by_score"].delete_many({})


def publish_statistics(data):
    publish_fixtures_players_statistics_to_rabbitmq(data.statistics)
    print(f"Estadísticas de {len(data.statistics)} partidos publicadas. Calculando puntajes...")
    # Finish only when rules_api is done: two overlapping calculations count twice
    wait_for("los puntajes", "rules_api", data.has_scores)
    print(f"{data.expected_scores} puntajes calculados.")


def finish_statistics(data):
    """Scores add up, so nothing is published again while a previous calculation may continue."""
    waiting = count_waiting(config["rabbitmq"]["queue_statistics"])
    progress = (data.count_scores(), data.count_statistics())
    if progress == (0, 0) and not waiting:
        publish_statistics(data)
        return

    print("Hay un cálculo de puntajes sin terminar. Esperando...")
    last_change = time.time()
    while not data.has_scores():
        time.sleep(1)
        current = (data.count_scores(), data.count_statistics())
        if current != progress:
            progress, last_change = current, time.time()
        elif time.time() - last_change > STALLED:
            if count_waiting(config["rabbitmq"]["queue_statistics"]):
                sys.exit("Carga incompleta: rules_api no está calculando. Revisá 'docker compose logs rules_api'.")
            # Nothing is waiting and nothing advances: the messages were lost
            print("El cálculo quedó incompleto. Empezando de nuevo...")
            data.delete_scores()
            publish_statistics(data)
            return
    print(f"{data.expected_scores} puntajes calculados.")


def main():
    data = SampleData(MongoDB.get_client())

    if "--recalcular" in sys.argv:
        if not data.count_statistics():
            sys.exit("Todavía no hay datos: ejecutá primero la carga inicial.")
        data.delete_scores()
        publish_statistics(data)
        return

    if data.has_other_matches():
        print("Hay partidos que no son de ejemplo: no se carga nada.")
        return

    complete = True

    if not data.has_teams():
        complete = False
        publish_teams_to_rabbitmq(data.teams)
        print(f"{len(data.teams)} equipos publicados.")
        wait_for("los equipos", "league_api", data.has_teams)

    if not (data.has_league_players() and data.has_my_team_players()):
        complete = False
        publish_players_to_rabbitmq(data.players)
        print(f"{len(data.players)} jugadores publicados.")
        wait_for("los jugadores", "league_api", data.has_league_players)
        wait_for("los jugadores", "my_team_api", data.has_my_team_players)

    if not (data.has_fixtures() and data.has_my_team_fixtures()):
        complete = False
        publish_fixtures_to_rabbitmq(data.fixtures)
        print(f"{len(data.fixtures)} partidos publicados.")
        # league_api saves the statistics inside the match: it has to exist first
        wait_for("los partidos", "league_api", data.has_fixtures)
        wait_for("los partidos", "my_team_api", data.has_my_team_fixtures)

    if not data.has_scores():
        complete = False
        finish_statistics(data)

    print("Los datos de ejemplo ya estaban cargados." if complete else "Carga completa.")


if __name__ == "__main__":
    main()
