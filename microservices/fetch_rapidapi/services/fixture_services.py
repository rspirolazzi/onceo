from mongo import get_database
from fetch_fixtures import fetch_fixtures
from fetch_fixtures_players_statistics import fetch_fixtures_players_statistics
from logger import get_logger
from data_policy import strip

logger = get_logger(__name__)

def get_or_fetch_fixtures(fixture_ids=None):
    """
    Verifica si existen registros en la colección 'fixtures' de MongoDB.
    Si existen, los devuelve. Si no, realiza el fetch y los guarda.

    Args:
        fixture_ids (list, optional): Lista de IDs de fixtures a filtrar. Si es None, devuelve todos los fixtures.

    Returns:
        list: Lista de fixtures procesados.
    """
    db = get_database()
    fixtures_collection = db['fixtures']

    if fixtures_collection.count_documents({}) > 0:
        logger.info("Registros encontrados en la colección 'fixtures'. Obteniendo datos desde MongoDB.")
        query = {"fixture.id": {"$in": fixture_ids}} if fixture_ids else {}
        fixtures = list(fixtures_collection.find(query, {"_id": 0}))
    else:
        logger.info("No se encontraron registros en la colección 'fixtures'. Realizando fetch de fixtures.")
        param_ids = ",".join(map(str, fixture_ids)) if fixture_ids else None
        fixtures = strip(fetch_fixtures(param_ids))
        if fixtures:
            fixtures_collection.insert_many(fixtures)
            logger.info("Fixtures guardados exitosamente en la colección 'fixtures'.")
        else:
            logger.warning("No se obtuvieron fixtures durante el fetch.")

    return fixtures

def get_or_fetch_fixtures_players_statistics(fixture_id):
    """
    Verifica si existen registros en la colección 'fixtures_players_statistics' de MongoDB para un fixture específico.
    Si existen, los devuelve. Si no, realiza el fetch y los guarda.

    Args:
        fixture_id (int): ID del fixture para el cual obtener las estadísticas de jugadores.

    Returns:
        list: Lista de estadísticas de jugadores procesadas.
    """
    db = get_database()
    stats_collection = db['fixtures_players_statistics']

    stats = list(stats_collection.find({"fixture_id": fixture_id}, {"_id": 0}))
    if stats:
        logger.info(f"Registros encontrados en la colección 'fixtures_players_statistics' para el fixture con ID {fixture_id}.")
    else:
        logger.info(f"No se encontraron registros en la colección 'fixtures_players_statistics' para el fixture con ID {fixture_id}. Realizando fetch de estadísticas.")
        stats = strip(fetch_fixtures_players_statistics(fixture_id))
        if stats:
            stats_collection.insert_one({"fixture_id": fixture_id, "statistics": stats})
            logger.info(f"Estadísticas guardadas exitosamente en la colección 'fixtures_players_statistics' para el fixture con ID {fixture_id}.")
        else:
            logger.warning(f"No se obtuvieron estadísticas durante el fetch para el fixture con ID {fixture_id}.")

    return stats
