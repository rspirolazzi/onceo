"""
Carga los datos de ejemplo de dummy/ publicándolos en RabbitMQ, sin llamar a la API externa.

    python seed_dummy.py                carga inicial (no hace nada si ya está cargado)
    python seed_dummy.py --recalcular   borra los puntajes calculados y los vuelve a generar
"""
import json
import re
import sys
import time
from pathlib import Path

from mongo import MongoDB
from publisher.fixtures import publish_fixtures_to_rabbitmq
from publisher.fixtures_players_statistics import publish_fixtures_players_statistics_to_rabbitmq
from publisher.players import publish_players_to_rabbitmq
from publisher.teams import publish_teams_to_rabbitmq

DUMMY = Path(__file__).parent / "dummy"
TIMEOUT = 180


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def id_from(path):
    return int(re.search(r"(\d+)$", path.stem).group(1))


def wait_for(description, condition):
    deadline = time.time() + TIMEOUT
    while not condition():
        if time.time() > deadline:
            sys.exit(f"Tiempo agotado esperando: {description}")
        time.sleep(1)


def publish_statistics(fixture_ids, rules):
    stats = [
        {"fixture_id": id_from(path), "statistics": load(path)}
        for path in DUMMY.glob("fixtures_players_statistics_*.json")
    ]
    # Mismo orden que los partidos: el puntaje del jugador es acumulativo
    order = {fixture_id: i for i, fixture_id in enumerate(fixture_ids)}
    stats.sort(key=lambda s: order[s["fixture_id"]])
    publish_fixtures_players_statistics_to_rabbitmq(stats)
    print(f"Estadísticas de {len(stats)} partidos publicadas. Calculando puntajes...")

    # Terminar recién cuando rules_api procesó todo: dos cálculos solapados suman doble
    expected = {
        (player["player"]["id"], s["fixture_id"])
        for s in stats for team in s["statistics"] for player in team["players"]
    }
    wait_for(
        "puntajes calculados por rules_api",
        lambda: rules["players_score_by_fixtures"].count_documents({}) >= len(expected),
    )
    print(f"{len(expected)} puntajes calculados.")


def main():
    client = MongoDB.get_client()
    league = client["fuchibol"]
    rules = client["rules_fuchibol"]
    fixtures = sorted(load(DUMMY / "fixtures.json"), key=lambda f: f["fixture"]["timestamp"])
    fixture_ids = [f["fixture"]["id"] for f in fixtures]
    loaded = league["fixtures"].find_one({"players_statistics": {"$exists": True}}) is not None

    if "--recalcular" in sys.argv:
        if not loaded:
            sys.exit("Todavía no hay datos: ejecutá primero la carga inicial.")
        rules["players_score_by_fixtures"].delete_many({})
        rules["players_by_score"].delete_many({})
        publish_statistics(fixture_ids, rules)
        return

    if loaded:
        # Los puntajes se acumulan: volver a publicar las estadísticas los duplicaría
        print("Los datos de ejemplo ya están cargados.")
        return

    teams = load(DUMMY / "teams.json")
    publish_teams_to_rabbitmq(teams)
    print(f"{len(teams)} equipos publicados.")

    for path in DUMMY.glob("players_*.json"):
        players = load(path)
        for player in players:
            player["player"]["team_id"] = id_from(path)
        publish_players_to_rabbitmq(players)
    print("Jugadores publicados.")

    publish_fixtures_to_rabbitmq(fixtures)
    print(f"{len(fixtures)} partidos publicados.")

    # league_api guarda las estadísticas dentro del partido: tiene que existir antes
    wait_for(
        "partidos guardados por league_api",
        lambda: league["fixtures"].count_documents({"fixture.id": {"$in": fixture_ids}}) == len(fixture_ids),
    )
    publish_statistics(fixture_ids, rules)


if __name__ == "__main__":
    main()
