## SharePoint → PostgreSQL Sync

This repository syncs data from multiple SharePoint lists into PostgreSQL tables using the Microsoft Graph API.

### It is designed to scale cleanly for 15–20 SharePoint lists without copy-paste scripts by using:

- one shared Graph client

- one shared PostgreSQL upsert engine

- one job file per SharePoint list

- one main runner (cron / scheduler friendly)

## STACK

### Ingestion Service

- Python 3.9+
- Microsoft Graph API
- Requests
- psycopg2 (PostgreSQL)
- Batch UPSERTs (execute_values)
- Environment-based configuration (.env)

### Data Platform

- PostgreSQL
- UUID primary keys
- Lookup ID–based relationships
- Foreign key–safe upserts

### Deployment & Scheduling

Azure Functions (Timer Trigger)
Azure App Service (Scheduled WebJobs)
Azure Container Apps (Scheduled Jobs)

### FEATURES

- Sync SharePoint Lists to PostgreSQL tables
- Supports SharePoint Lookup fields via lookup IDs
- Idempotent runs (safe to re-run)
- Batch inserts and updates for performance
- Per-list job isolation
- Dry-run and limit modes for validation
- Designed for automated daily execution

### PROJECT STRUCTURE

```markdown
sp_to_pg_sync/
│
├── .env # Environment variables
├── requirements.txt # Python dependencies
├── read.md
│
├── main.py # Main job runner (cron / Azure entrypoint)
├── graph_client.py # Microsoft Graph auth + list fetch
├── db.py # PostgreSQL connection + batch upsert
│
├── jobs/ # One file per SharePoint list
│ ├── **init**.py
│ ├── organizations.py # Customer Groups → organizations
│ └── buildings.py # Buildings → buildings
│
└── logs/ # (optional) runtime logs
```

### ENVIRONMENT VARIABLES

Create a .env file in the project root:

```
TENANT_ID=...
CLIENT_ID=...
CLIENT_SECRET=...

SP_HOSTNAME=cutone.sharepoint.com
SP_SITE_PATH=/sites/Operations

SP_LIST_ID_ORGANIZATIONS=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
SP_LIST_ID_BUILDINGS=yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy

PGHOST=...
PGPORT=5432
PGDATABASE=...
PGUSER=...
PGPASSWORD=...

DEFAULT_TIMEZONE=America/New_York
```

## HOW TO GET A SHAREPOINT LIST ID

Open Microsoft Graph Explorer
https://developer.microsoft.com/graph/graph-explorer

Sign in with a SharePoint-authorized account

Run:

GET https://graph.microsoft.com/v1.0/sites/cutone.sharepoint.com:/sites/Operations:/lists

Copy the id value of the list you want

Add it to .env

## RUNNING THE SYNC

All syncs are executed through main.py.

### Organizations

```
python main.py --job organizations --dry-run
python main.py --job organizations
```

### Buildings

```
python main.py --job buildings --limit 5 --dry-run
python main.py --job buildings --limit 5
python main.py --job buildings
```

### ADDING A NEW SHAREPOINT LIST

- Create a new file in jobs/
- Implement:
  - map_item(item)
  - is_valid(row)
  - UPSERT_SQL
  - to_values(row)
- Register the job in main.py
- Add the List ID to .env
