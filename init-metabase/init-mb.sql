-- Create Metabase metadata database and a user with full privileges so it can store its own meta info
CREATE DATABASE metabase_metadata;
CREATE USER metabase_user WITH PASSWORD 'metabase_password';
GRANT ALL PRIVILEGES ON DATABASE metabase_metadata TO metabase_user;

-- Grant metabase_user ownership of metabase_metadata database
\connect metabase_metadata
GRANT ALL ON SCHEMA public TO metabase_user;
ALTER DATABASE metabase_metadata OWNER TO metabase_user;

-- Switch back to the analytics_db
\connect analytics_db

-- Create a read-only user for Metabase to qeury the pokemon data model
CREATE USER metabase_readonly WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE analytics_db TO metabase_readonly;
GRANT USAGE ON SCHEMA public TO metabase_readonly;

-- Allow SELECT on existing tables
GRANT SELECT ON ALL TABLES IN SCHEMA public TO metabase_readonly;

-- Ensure SELECT is granted automatically for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO metabase_readonly;