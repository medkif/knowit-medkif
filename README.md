# Pokemon Fetcher
Pokemon Fetcher is a solution that fetches data from PokeApi and loads it into a containerized PostgreSQL database, allowing visualizations to be build in the open-source tool Metabase.
## Goal
Practice using local tools, containerization and open-source tooling for BI.
## Prerequisites
Download docker desktop on your device https://www.docker.com/products/docker-desktop/

## API
Data is fetched from the PokeApi: https://pokeapi.co/docs/v2 

## Database
All analytical data fetched from the pokemon API will be in the database `analytics_db`.

Tables in this database:
- `pokemon (dimension)`: Core Pokemon attributes
- `type (dimension)`: Pokemon types (grass, fire, etc.)
- `pokemon_type` (bridge): Many-to-many - Pokemon↔Type mapping
- `pokemon_stat (fact)`: Pokemon statistics (HP, attack, etc.)

## BI Tooling
As BI tool I went with Metabase, which is a open-source tool for building dashboards and has native integration to Postgres. Metabase will have it's metadata hosted in Postgres in a separate database called `metabase_metadata`.
## How to run

1. Orient to your project repo and clone the repo there
    ```
    git clone https://github.com/medkif/knowit-medkif.git .
    ```
2. copy the example environment file and fill in the missing secrets 
    ```
    cp .env.example .env 
    ```
3. Edit the .env file where needed.
4. Give execute rights to metabase-postgres initialization file.
    ```
    chmod +x init-metabase/init-mb.sh
    ```

5. Run the docker-compose file
    ```
    docker compose up -d
    ```
    - This will start the PostgreSQL database.
    - Initialize the Metabase metadata database (metabase will store its own information in postgres).
    - Execute the cron job (etl process).

    You can follow the logs using 

    ```
    docker compose logs -f
    ```

6. Launch the BI open-source tool Metabase to create nice and shiny dashboards for NerdFactsAreFun.
    - Access Metabase at: http://localhost:3000
    - First time you will need to create an account and connect to the postgres database. The settings in the setup require values like
    - All dashboards, questions, connection setups get saved in the container volume `pgdata` as specified in the docker compose file.
7. If you want to start everything from scratch, just run

    ```
    docker compose down -v
    ```