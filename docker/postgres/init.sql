-- Initialize CMMS database
CREATE DATABASE cmms;
CREATE USER cmms_user WITH PASSWORD 'cmms_password';
GRANT ALL PRIVILEGES ON DATABASE cmms TO cmms_user;
ALTER USER cmms_user CREATEDB;
