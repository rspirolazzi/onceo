from logger import get_logger
from mongo import MongoDB
from process_methods import process_teams, process_players, process_fixtures, process_fixtures_players_statistics  # Import process methods

# Get logger instance
logger = get_logger(__name__)

def main():
    """
    Inicia el proceso principal del programa en modo consola.

    Ofrece las siguientes opciones:
    1. Procesar Teams: Ejecuta process_teams() y process_players().
       Permite ingresar opcionalmente IDs de equipos separados por coma.
    2. Procesar Fixtures: Ejecuta process_fixtures() y process_fixtures_players_statistics().
       Permite ingresar opcionalmente IDs de fixtures separados por coma.
    """
    logger.info("Inicio del programa en modo consola.")
    # An earlier import may have saved images and injury status
    MongoDB.clean_saved_data()
    while True:
        print("\nSeleccione una opción:")
        print("1. Procesar Teams")
        print("2. Procesar Fixtures")
        print("3. Salir")
        
        try:
            option = int(input("Ingrese el número de la opción deseada: "))
            if option == 1:
                logger.info("Opción seleccionada: Procesar Teams.")
                team_ids_input = input("Ingrese los IDs de los equipos separados por coma (opcional): ").strip()
                team_ids = [int(id.strip()) for id in team_ids_input.split(",")] if team_ids_input else None
                teams = process_teams(team_ids=team_ids)  # Pass optional team IDs
                process_players(teams)
            elif option == 2:
                logger.info("Opción seleccionada: Procesar Fixtures.")
                fixture_ids_input = input("Ingrese los IDs de los fixtures separados por coma (opcional): ").strip()
                fixture_ids = [int(id.strip()) for id in fixture_ids_input.split(",")] if fixture_ids_input else None
                fixtures = process_fixtures(fixture_ids=fixture_ids)  # Pass optional fixture IDs
                process_fixtures_players_statistics(fixtures)
            elif option == 3:
                logger.info("Saliendo del programa.")
                print("Programa finalizado.")
                break
            else:
                print("Opción no válida. Intente nuevamente.")
        except ValueError:
            print("Entrada no válida. Por favor, ingrese un número.")

if __name__ == "__main__":
    main()