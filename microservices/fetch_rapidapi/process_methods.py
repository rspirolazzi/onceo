import os
import json
from fetch_teams import fetch_teams
from fetch_players import fetch_players
from fetch_fixtures import fetch_fixtures
from fetch_fixtures_players_statistics import fetch_fixtures_players_statistics
from publisher.teams import publish_teams_to_rabbitmq
from publisher.players import publish_players_to_rabbitmq
from publisher.fixtures import publish_fixtures_to_rabbitmq
from publisher.fixtures_players_statistics import publish_fixtures_players_statistics_to_rabbitmq
from logger import get_logger
from services.team_services import get_or_fetch_teams
from services.player_services import get_or_fetch_players
from services.fixture_services import get_or_fetch_fixtures, get_or_fetch_fixtures_players_statistics

# Get logger instance
logger = get_logger(__name__)

def process_teams(team_ids=None):
    """
    Procesa los equipos de fútbol.

    Args:
        team_ids (list, optional): Lista de IDs de equipos a procesar. Si es None, procesa todos los equipos.

    Returns:
        list: Lista de equipos procesados.
    """
    teams = get_or_fetch_teams(team_ids)
    if not teams:
        logger.warning("No se encontraron equipos para procesar.")
        return []

    publish_teams_to_rabbitmq(teams)
    logger.info("Equipos publicados en RabbitMQ exitosamente.")
    return teams

def process_players(teams):
    """
    Itera sobre los equipos y obtiene y publica los jugadores asociados a cada equipo.
    """
    for player in teams:
        team_id = player['team']['id']
        logger.info(f"Procesando jugadores para el equipo con ID {team_id}.")
        players = get_or_fetch_players(team_id)
        if not players:
            logger.warning(f"No se encontraron jugadores para el equipo con ID {team_id}.")
            continue

        publish_players_to_rabbitmq(players)
        logger.info(f"Jugadores del equipo con ID {team_id} publicados en RabbitMQ exitosamente.")

def process_fixtures(fixture_ids=None):
    """
    Procesa los fixtures.

    Args:
        fixture_ids (list, optional): Lista de IDs de fixtures a procesar. Si es None, procesa todos los fixtures.

    Returns:
        list: Lista de fixtures procesados.
    """
    fixtures = get_or_fetch_fixtures(fixture_ids)
    if not fixtures:
        logger.warning("No se encontraron fixtures para procesar.")
        return []

    publish_fixtures_to_rabbitmq(fixtures)
    logger.info("Fixtures publicados en RabbitMQ exitosamente.")
    return fixtures

def process_fixtures_players_statistics(fixtures):
    """
    Procesa las estadísticas de jugadores para cada fixture.
    """
    for fixture in fixtures:
        fixture_id = fixture['fixture']['id']
        logger.info(f"Procesando estadísticas de jugadores para el fixture con ID {fixture_id}.")
        stats = get_or_fetch_fixtures_players_statistics(fixture_id)
        if not stats:
            logger.warning(f"No se encontraron estadísticas de jugadores para el fixture con ID {fixture_id}.")
            continue

        stat = {
            "fixture_id": fixture_id,
            "statistics": stats
        }
        publish_fixtures_players_statistics_to_rabbitmq([stat])
        logger.info(f"Estadísticas de jugadores del fixture con ID {fixture_id} publicadas en RabbitMQ exitosamente.")
