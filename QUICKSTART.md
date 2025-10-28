# Quick Start Guide

Get the DBOS Workflows UI running in under 2 minutes!

## Step 1: Choose Your Deployment Method

### Option A: Local Python (Fastest for Development)

```bash
# From the dbos_ui directory
make start
```

That's it! Open http://localhost:8080

### Option B: Docker Compose (Recommended)

```bash
# From the dbos_ui directory
make compose-up
```

Open http://localhost:8080

Stop it with:
```bash
make compose-down
```

### Option C: Docker (Manual)

```bash
make docker-up
```

Open http://localhost:8080

## Step 2: Configure Your Database

By default, the monitor connects to the example app's database. To connect to a different database:

### SQLite
```bash
DBOS_SYSTEM_DATABASE_URL=sqlite:///path/to/your/database.sqlite make start
```

### PostgreSQL
```bash
DBOS_SYSTEM_DATABASE_URL=postgresql://user:pass@localhost:5432/dbos make start
```

## Step 3: Use the UI

1. **View Workflows**: See all your workflows in the main tab
2. **Filter**: Use the filters to find specific workflows
3. **Inspect**: Click "View Details" to see steps, inputs, outputs
4. **Manage**: Cancel, resume, or restart workflows as needed
5. **Monitor Queues**: Switch to the Queues tab to see enqueued workflows

## Common Tasks

### Connect to Multiple DBOS Apps

Run multiple monitors on different ports:

```bash
# Terminal 1: Monitor app1
DBOS_SYSTEM_DATABASE_URL=sqlite:///app1.sqlite PORT=8080 make start

# Terminal 2: Monitor app2
DBOS_SYSTEM_DATABASE_URL=postgresql://localhost/app2 PORT=8081 make start
```

### View Logs

```bash
# Local Python: check terminal
# Docker:
make logs
```

### Stop the Monitor

```bash
# Local Python:
make down
# or just Ctrl+C

# Docker:
make docker-down

# Docker Compose:
make compose-down
```

### Troubleshooting

**Port already in use?**
```bash
PORT=9000 make start
```

**Can't connect to database?**
- Check your `DBOS_SYSTEM_DATABASE_URL`
- For PostgreSQL, ensure the server is running
- For SQLite, ensure the file path is correct

**Need help?**
```bash
make help
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out the API endpoints for programmatic access
- Customize the UI in `static/index.html`

## Tips

- The UI auto-refreshes when you click "Refresh" or change filters
- Workflow IDs are clickable for easy copying
- All timestamps are in your local timezone
- The search supports workflow ID prefixes for easy filtering
- Use the "About" tab to verify your database connection

Enjoy monitoring your DBOS workflows! 🚀
