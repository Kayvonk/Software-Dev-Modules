# PostgreSQL Setup

## What You'll Learn
- Installing PostgreSQL on Windows, macOS, and Linux
- Using the `psql` command-line client
- Essential `psql` meta-commands
- pgAdmin as a GUI alternative
- Creating a database, user, and granting permissions
- The PostgreSQL connection string format

## Explanation

PostgreSQL (often abbreviated "Postgres") is a free, open-source relational database that has been in active development since 1996. It is the most feature-complete open-source database available, and the default choice for most new applications.

This lesson gets PostgreSQL running on your machine and teaches you the essential `psql` commands you'll use every day.

## Key Concepts

### Installation

**Windows**

Download the installer from https://www.postgresql.org/download/windows/

The EDB installer includes:
- PostgreSQL server
- pgAdmin 4 (GUI)
- Stack Builder (for extensions)
- Command-line tools (psql, pg_dump, etc.)

Default install path: `C:\Program Files\PostgreSQL\16\`

Add to PATH: `C:\Program Files\PostgreSQL\16\bin`

Or use Chocolatey:
```powershell
choco install postgresql
```

Or use Scoop:
```powershell
scoop install postgresql
```

**macOS**

Option 1 — Postgres.app (recommended for development):
1. Download from https://postgresapp.com/
2. Move to Applications
3. Click "Initialize" to create a cluster
4. Add to PATH: `export PATH="/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH"`

Option 2 — Homebrew:
```bash
brew install postgresql@16
brew services start postgresql@16
echo 'export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"' >> ~/.zshrc
```

**Linux (Ubuntu/Debian)**

```bash
# Install from the official PostgreSQL APT repository
sudo apt install -y curl ca-certificates
sudo install -d /usr/share/postgresql-common/pgdg
sudo curl -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc \
  --fail https://www.postgresql.org/media/keys/ACCC4CF8.asc
sudo sh -c 'echo "deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] \
  https://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" \
  > /etc/apt/sources.list.d/pgdg.list'
sudo apt update
sudo apt install -y postgresql-16

# Start the service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Connect as the postgres superuser
sudo -u postgres psql
```

**Linux (Fedora/RHEL/CentOS)**

```bash
sudo dnf install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-9-x86_64/pgdg-redhat-repo-latest.noarch.rpm
sudo dnf install -y postgresql16-server
sudo postgresql-16-setup initdb
sudo systemctl enable --now postgresql-16
sudo -u postgres psql
```

**Docker (all platforms — quickest for development)**

```bash
docker run -d \
  --name postgres-dev \
  -e POSTGRES_USER=chatuser \
  -e POSTGRES_PASSWORD=secret \
  -e POSTGRES_DB=chatapp \
  -p 5432:5432 \
  postgres:16

# Connect with psql
psql postgresql://chatuser:secret@localhost:5432/chatapp
```

### Creating a database and user

Connect as the superuser first:

```bash
# Windows/macOS: psql opens as current user (if superuser)
psql

# Linux: su to postgres user
sudo -u postgres psql
```

Then run these SQL commands:

```sql
-- Create the database
CREATE DATABASE chatapp;

-- Create a dedicated user (never use the superuser for your app)
CREATE USER chatuser WITH PASSWORD 'secret';

-- Grant the user all permissions on the database
GRANT ALL PRIVILEGES ON DATABASE chatapp TO chatuser;

-- PostgreSQL 15+ requires this additional grant for creating tables
\c chatapp
GRANT ALL ON SCHEMA public TO chatuser;

-- Verify
\l   -- list all databases
\du  -- list all users/roles

-- Connect to the new database as the new user
\c chatapp chatuser
```

### psql command-line client

`psql` is the official PostgreSQL interactive terminal. Learning it is worth the investment — it's available everywhere PostgreSQL is.

**Connecting:**

```bash
# By components
psql -h localhost -p 5432 -U chatuser -d chatapp

# By connection string (URL format)
psql postgresql://chatuser:secret@localhost:5432/chatapp

# Shorthand (uses current Unix username, default port 5432)
psql chatapp
```

### psql meta-commands

Meta-commands start with `\` and are not SQL — they are interpreted by the `psql` client itself.

| Command | Description |
|---|---|
| `\l` or `\list` | List all databases |
| `\c dbname` | Connect to a different database |
| `\c dbname user` | Connect as a specific user |
| `\dt` | List all tables in current schema |
| `\dt schema.*` | List tables in a specific schema |
| `\d tablename` | Describe a table (columns, types, indexes, constraints) |
| `\d+ tablename` | Extended description (includes storage, comments) |
| `\di` | List all indexes |
| `\dv` | List all views |
| `\df` | List all functions |
| `\du` | List all roles/users |
| `\dn` | List all schemas |
| `\timing` | Toggle execution time display |
| `\e` | Open last query in your `$EDITOR` |
| `\i filename.sql` | Execute SQL from a file |
| `\o filename.txt` | Redirect output to a file |
| `\x` | Toggle expanded display (useful for wide rows) |
| `\q` | Quit psql |
| `\?` | Help for meta-commands |
| `\h SELECT` | Help for a specific SQL command |

**Examples:**

```bash
# Describe the messages table
\d messages

# Show query timing
\timing
SELECT COUNT(*) FROM messages;
-- Time: 2.347 ms

# Expanded mode for wide results
\x
SELECT * FROM users LIMIT 1;
-- Output is vertical: column: value per line

# Run a SQL file
\i schema.sql

# Search for tables matching a pattern
\dt user*
```

### pgAdmin — GUI overview

pgAdmin 4 is a web-based GUI for PostgreSQL. It ships with the Windows/macOS installer.

Launch pgAdmin:
- Windows: Start Menu → pgAdmin 4
- macOS: Applications → pgAdmin 4
- Docker: `docker run -p 5050:80 -e PGADMIN_DEFAULT_EMAIL=you@example.com -e PGADMIN_DEFAULT_PASSWORD=admin dpage/pgadmin4`

Key features:
- **Object browser** (left panel): navigate databases → schemas → tables → columns/indexes/constraints
- **Query Tool**: write and execute SQL; view results in a grid; save queries to files
- **ERD Tool**: automatically generates a visual diagram from your existing schema
- **Backup/Restore**: point-and-click `pg_dump` / `pg_restore`
- **Dashboard**: see active connections, query throughput, cache hit rate

For most day-to-day work, `psql` is faster. pgAdmin shines for schema exploration, query development, and explaining query plans visually.

### Connection string format

The PostgreSQL connection string (also called a DSN — Data Source Name) is used by all drivers and tools:

```
postgresql://[user[:password]@][host[:port]][/dbname][?param=value&...]

Examples:
postgresql://chatuser:secret@localhost:5432/chatapp
postgresql://chatuser:secret@localhost/chatapp          (default port 5432)
postgresql://chatuser@/chatapp                          (no password, Unix socket)
postgresql://chatuser:secret@db.example.com:5432/chatapp?sslmode=require
postgresql://chatuser:secret@localhost/chatapp?connect_timeout=10
```

Common connection string parameters:

| Parameter | Values | Description |
|---|---|---|
| `sslmode` | `disable`, `require`, `verify-full` | SSL mode |
| `connect_timeout` | integer (seconds) | Connection timeout |
| `application_name` | string | Shown in pg_stat_activity |
| `options` | `-c setting=value` | Set server config parameters |

In code (Node.js with `pg`):
```javascript
import { Pool } from 'pg';
const pool = new Pool({ connectionString: process.env.DATABASE_URL });
```

In code (C# with Npgsql):
```csharp
var dataSource = NpgsqlDataSource.Create(Environment.GetEnvironmentVariable("DATABASE_URL")!);
```

In code (Rust with sqlx):
```rust
let pool = sqlx::PgPool::connect(&std::env::var("DATABASE_URL")?).await?;
```

## Try It

1. Install PostgreSQL using your platform's method above. Verify with `psql --version`.
2. Run the three SQL commands in "Creating a database and user" to create `chatapp` and `chatuser`.
3. Connect with `psql postgresql://chatuser:secret@localhost:5432/chatapp`. Run `\dt` (should be empty). Run `\d pg_user` to describe the built-in users view.
4. In psql, type `\timing` then run `SELECT NOW();` five times. Observe the execution times.
5. Create a table: `CREATE TABLE test (id SERIAL PRIMARY KEY, name TEXT);`. Run `\d test` to see its structure. Drop it: `DROP TABLE test;`.

## Summary

PostgreSQL is installed as a service that listens on port 5432. Create a dedicated user and database for each application — never use the superuser. `psql` is the CLI client; learn its meta-commands (`\dt`, `\d`, `\l`, `\c`, `\i`, `\q`). pgAdmin provides a GUI for schema exploration and query development. Connection strings follow the format `postgresql://user:password@host:port/database`. The `\d tablename` command is your most-used command — it describes columns, types, indexes, and constraints in one view.
