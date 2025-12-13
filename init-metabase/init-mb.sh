#!/bin/bash
psql -U postgres <<-EOSQL
    CREATE DATABASE metabase_metadata;
    CREATE USER metabase_user WITH PASSWORD '${MB_DB_PASS}';
    GRANT ALL PRIVILEGES ON DATABASE metabase_metadata TO metabase_user;
    
    \c metabase_metadata
    GRANT ALL ON SCHEMA public TO metabase_user;
    ALTER DATABASE metabase_metadata OWNER TO metabase_user;
    
    \c ${DB_NAME}
    CREATE USER metabase_readonly WITH PASSWORD '${MB_READONLY_PASS}';
    GRANT CONNECT ON DATABASE ${DB_NAME} TO metabase_readonly;
    GRANT USAGE ON SCHEMA public TO metabase_readonly;
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO metabase_readonly;
    ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO metabase_readonly;
EOSQL