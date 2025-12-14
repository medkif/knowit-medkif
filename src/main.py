import os
from datetime import datetime
from pathlib import Path
import psycopg2
from dotenv import load_dotenv
from utils import check_is_running_in_docker
from etl import fetch_pokemon_urls,fetch_pokemon_data,transform_data,create_tables,load_to_postgres

# Try to load .env file if it exists (local dev)
env_path = Path(__file__).resolve().parent.parent / "../.env"
if env_path.exists():
    print(f'loading environment file {env_path}.')
    load_dotenv(env_path)

# Database configuration
if check_is_running_in_docker():
    TARGET_DIR = os.getenv('DATA_DIR')
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),  # Uses 'postgres' in Docker, 'localhost' locally
        'port': int(os.getenv('DB_PORT', 5432)),
        'dbname': os.getenv('DB_NAME', 'analytics_db'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'mysecretpassword')
    }
else:
    TARGET_DIR = '../data'
    DB_CONFIG = {
        'host': 'localhost',  # Uses 'postgres' in Docker, 'localhost' locally
        'port': int(os.getenv('DB_PORT', 5432)),
        'dbname': os.getenv('DB_NAME', 'analytics_db'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'mysecretpassword')
    }

def main() ->None:
    print(f"main: Running main at {datetime.now()}")

    # Extract
    pokemon_urls = fetch_pokemon_urls()
    fetch_pokemon_data(pokemon_urls, target_directory=TARGET_DIR)
    
    # Transform
    source_data_path = f'{TARGET_DIR}/pokemon_data.json'
    transform_data(source_path=source_data_path,target_directory=TARGET_DIR)
    
    # Load to Postgres
    conn = psycopg2.connect(**DB_CONFIG)
    
    create_tables(conn) # Create the data model tables (will drop)
    load_to_postgres(conn, TARGET_DIR)
    
    # TODO: Need to close the connection
    print("main: Data updated. Metabase is available at: http://localhost:3000")


if __name__ == "__main__":
    main()