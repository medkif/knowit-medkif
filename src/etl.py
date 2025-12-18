import time
import requests
import psycopg2
import pandas as pd
from utils import read_data,write_local_file

API_URL = 'https://pokeapi.co/api/v2/pokemon'

# API Stuff
def make_api_call(url:str,header = None, param =None)->any:
    """Makes API call with optional header and params. Returns the response object."""
    try:
        response = requests.get(url=url, headers=header, params=param)
    except Exception as e:
        print(f"make_api_call: ERROR when sending API request to {url}: {e}")
        raise e
    if not response.ok:
        print('make_api_call: WARNING: Response code returned not ok. Code: ',response.status_code)
    return response

def fetch_pokemon_urls()->list[str]:
    """Fetches all the urls returned for each pokemon, which can be used to fetch more information."""
    
    url = API_URL

    # Initialize API response data structure
    data = []
    iter=0 # loop counter
    while url is not None:
        print(f"fetch_pokemon_urls: {iter}: Fetching {url}")

        # Make API call to get pokemon urls
        response = make_api_call(url=url)

        # Extract urls from responses
        page_data = response.json().get("results",None)
        
        for entry in page_data:
            data.append(entry['url'])
        
        url = response.json().get("next",None) # Get next url in the paginated response
        iter=iter+1
    print("fetch_pokemon_urls: fetched urls.")
    return data

def fetch_pokemon_data(pokemon_urls:list[str],target_directory:str)->str:
    """fetch_pokemon_data: Calls all the urls in input list 'pokemon_urls' 
    and saves the data in local folder 'target_directory'. Returns the filename"""
    sleep_time = 2
    full_data = []

    for iter,url in enumerate(pokemon_urls):

        # Print information every 100th iteration.
        if iter%100==0 and iter!=0: 
            print(f"fetch_pokemon_data: {iter}: Fetching {url}")
            print(f"fetch_pokemon_data: {iter}: sleeping {sleep_time} seconds for fair use!")
            time.sleep(sleep_time) 

        response = make_api_call(url=url)
        
        data = response.json()

        # Let's filter the data early to keep the volume down.
        #   Generally I prefer storing all raw data fetched because there might be more use cases later.
        #   i.e., Incrementally fetching the full dataset > fitlering the dataset.
        # I want to save the data as close to it's original shape as possible in raw.
        data_filtered = {
            "id": data.get("id"),
            "name": data.get("name"),
            "height": data.get("height"),
            "weight": data.get("weight"),
            "is_default": data.get("is_default"),
            "order": data.get("order"),
            "types": data.get("types"),
            "stats": data.get("stats")
        }
        full_data.append(data_filtered)
    
    print("fetch_pokemon_data: Fetched raw data.")
    # Write the raw data to target_directory
    raw_data_filename=f'{target_directory}/pokemon_data.json'
    
    write_local_file(filename=raw_data_filename,content=full_data)
    return raw_data_filename

# Transformations of data
def transform_data(source_path:str,target_directory:str)->None:
    """transform_data: takes in the source path to the raw data and makes
    transformations to conform data to data model.
    
    TODO: Use something like Polars for cozy dataframe API.
    """
    data = read_data(filename=source_path)

    # Initialize lists for each table
    dim_pokemon = []
    dim_type = []
    bridge_pokemon_type = []
    fact_pokemon_stat = []
    unique_types = {}

    for i,row in enumerate(data):
        if i%100==0 and i!=0: 
            print(f"transform_data: Transforming row {i+1}")

        # pokemon (dim)
        dim_pokemon.append({
            "id": row.get("id"),
            "name": row.get("name"),
            "height": row.get("height"),
            "weight": row.get("weight"),
            "is_default": row.get("is_default"),
            "order_number": row.get("order")
        })

        # type (dim)
        for type_info in row['types']:

            type_name = type_info['type']['name']
            type_url = type_info['type']['url']
            type_id = int(type_url.rstrip('/').split('/')[-1]) # Extract the type_id from the URL

            if type_id not in unique_types:
                unique_types[type_id] = {
                    'type_id': type_id,
                    'type_name': type_name,
                    'type_url': type_url
            }
        # pokemon_type (bridge)
        bridge_pokemon_type.append({
            'pokemon_id': row['id'],
            'type_id': type_id, # Bug, takes only latest type_id
            'slot': type_info['slot']
        })
    
        # pokemon_stat (fact)
        for stat in row['stats']:
            fact_pokemon_stat.append({
                'pokemon_id': row['id'],
                'stat_name': stat['stat']['name'],
                'base_stat': stat['base_stat'],
                'effort': stat['effort'],
                'stat_url': stat['stat']['url']
        })
                    
    # Convert unique_types dict to list
    dim_type = list(unique_types.values())
    
    # Create DataFrames (in this case for easier printing and writing)
    df_pokemon = pd.DataFrame(dim_pokemon)
    df_type = pd.DataFrame(dim_type)
    df_pokemon_type = pd.DataFrame(bridge_pokemon_type)
    df_pokemon_stat = pd.DataFrame(fact_pokemon_stat)

    # Print to stdout
    print("\ntransform_data: --- POKEMON DIMENSION ---\n")
    print(df_pokemon)
    print("\ntransform_data: --- TYPE DIMENSION ---\n")
    print(df_type)
    print("\ntransform_data: --- POKEMON_TYPE BRIDGE ---\n")
    print(df_pokemon_type)
    print("\ntransform_data: --- POKEMON_STAT FACT ---\n")
    print(df_pokemon_stat)

    # Save to local directory
    write_local_file(f'{target_directory}/pokemon_dim.csv',df_pokemon)
    write_local_file(f'{target_directory}/type_dim.csv',df_type)
    write_local_file(f'{target_directory}/pokemon_type_bridge.csv',df_pokemon_type)
    write_local_file(f'{target_directory}/pokemon_stat_fact.csv',df_pokemon_stat)

def create_tables(conn:psycopg2.extensions.connection)->None:
    """
    create_tables: takes in open connection to postgresql db and creates tables.
    NOTE: Drops existing tables and recreates them.
    """
    cursor = conn.cursor()
    
    # Drop existing tables
    cursor.execute("""
        DROP TABLE IF EXISTS pokemon_stat CASCADE;
        DROP TABLE IF EXISTS pokemon_type CASCADE;
        DROP TABLE IF EXISTS type CASCADE;
        DROP TABLE IF EXISTS pokemon CASCADE;
    """)
    
    # Create pokemon dimension table
    cursor.execute("""
        CREATE TABLE pokemon (
            pokemon_id INT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            height INT,
            weight INT,
            is_default BOOLEAN,
            order_number INT
        );
    """)
    
    # Create type dimension table
    cursor.execute("""
        CREATE TABLE type (
            type_id INT PRIMARY KEY,
            type_name VARCHAR(50) NOT NULL,
            type_url VARCHAR(255)
        );
    """)
    
    # Create pokemon_type bridge table
    cursor.execute("""
        CREATE TABLE pokemon_type (
            pokemon_id INT,
            type_id INT,
            slot INT,
            PRIMARY KEY (pokemon_id, type_id),
            FOREIGN KEY (pokemon_id) REFERENCES pokemon(pokemon_id),
            FOREIGN KEY (type_id) REFERENCES type(type_id)
        );
    """)
    
    # Create pokemon_stat fact table
    cursor.execute("""
        CREATE TABLE pokemon_stat (
            pokemon_id INT,
            stat_name VARCHAR(50),
            base_stat INT,
            effort INT,
            stat_url VARCHAR(255),
            PRIMARY KEY (pokemon_id, stat_name),
            FOREIGN KEY (pokemon_id) REFERENCES pokemon(pokemon_id)
        );
    """)
    
    conn.commit()
    cursor.close()
    print("create_tables: Tables created.")

def load_to_postgres(conn:psycopg2.extensions.connection, source_dir:str)->None:
    """Reads the locally cached data from source_dir and loads the data into the predefined
    tables in postgres."""
    try:
        cursor = conn.cursor()

        # Upsert tables with data
        df_pokemon = pd.read_csv(f'{source_dir}/pokemon_dim.csv')
        df_type = pd.read_csv(f'{source_dir}/type_dim.csv')
        df_pokemon_type = pd.read_csv(f'{source_dir}/pokemon_type_bridge.csv')
        df_pokemon_stat = pd.read_csv(f'{source_dir}/pokemon_stat_fact.csv')

        pokemon_values = df_pokemon.values.tolist() # returns a list of lists
        type_values = df_type.values.tolist()
        pokemon_type_values = df_pokemon_type.values.tolist()
        stat_values = df_pokemon_stat.values.tolist()

        # Upsert data to table
        # Insert all rows as strings in values, postgres will handle types.

        for row in pokemon_values:

            cursor.execute("""
                INSERT INTO pokemon (pokemon_id, name, height, weight, is_default, order_number)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (pokemon_id) 
                DO UPDATE SET 
                    name = EXCLUDED.name,
                    height = EXCLUDED.height,
                    weight = EXCLUDED.weight,
                    is_default = EXCLUDED.is_default,
                    order_number = EXCLUDED.order_number
                """, row
            )
        print(f"load_to_postgres: Upsert to table pokemon complete.")
        
        for row in type_values:
            cursor.execute("""
            INSERT INTO type (type_id, type_name, type_url)
                VALUES (%s, %s, %s)
                ON CONFLICT (type_id) 
                DO UPDATE SET 
                    type_name = EXCLUDED.type_name,
                    type_url = EXCLUDED.type_url
                """, row)
        print(f"load_to_postgres: Upsert to table type complete.")

        # Insert pokemon_type bridge
        for row in pokemon_type_values:
            cursor.execute("""
                INSERT INTO pokemon_type (pokemon_id, type_id, slot)
                VALUES (%s, %s, %s)
                ON CONFLICT (pokemon_id, type_id) 
                DO UPDATE SET 
                    slot = EXCLUDED.slot
                """, row)
        print(f"load_to_postgres: Upsert to table pokemon_type complete.")
        
        # Insert pokemon_stat fact
        for row in stat_values:
            cursor.execute("""
                INSERT INTO pokemon_stat (pokemon_id, stat_name, base_stat, effort, stat_url)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (pokemon_id, stat_name) 
                DO UPDATE SET 
                    base_stat = EXCLUDED.base_stat,
                    effort = EXCLUDED.effort,
                    stat_url = EXCLUDED.stat_url
                """, row)
        print(f"load_to_postgres: Upsert to table pokemon_stat complete.")
        
        conn.commit()
        conn.close()

    except Exception as e:
        print(f"load_to_postgres: Error: {e}")