import os
import re
import json
from mongo import get_database
from logger import get_logger

logger = get_logger(__name__)

def import_fixtures_players_statistics_from_dummy():
    db = get_database()
    collection = db['fixtures_players_statistics']
    dummy_dir = os.path.join(os.path.dirname(__file__), "dummy")
    pattern = re.compile(r'^fixtures_players_statistics_(\d+)\.json$')

    for filename in os.listdir(dummy_dir):
        match = pattern.match(filename)
        if match:
            fixture_id = int(match.group(1))
            file_path = os.path.join(dummy_dir, filename)
            logger.info(f"Procesando archivo {filename} para fixture_id {fixture_id}")
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # data puede ser una lista de equipos con jugadores y estadísticas
                # Insertamos cada registro con el fixture_id correspondiente
                for record in data:
                    record_to_insert = {
                        "fixture_id": fixture_id,
                        "team": record.get("team"),
                        "players": record.get("players")
                    }
                    collection.insert_one(record_to_insert)
            logger.info(f"Datos de {filename} importados correctamente.")

if __name__ == "__main__":
    import_fixtures_players_statistics_from_dummy()
