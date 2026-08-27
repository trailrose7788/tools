# Local Operations

## Start

Run `scripts/start-local.ps1` from PowerShell. The API binds to `127.0.0.1:8000` and the desktop web UI binds to `127.0.0.1:1420`.

## Checks

- `GET http://127.0.0.1:8000/api/v1/health` checks process availability.
- `GET http://127.0.0.1:8000/api/v1/ready` checks database storage readiness.
- `http://127.0.0.1:8000/docs` exposes the local OpenAPI reference.

## Production notes

Copy `services/api/.env.production.example` to `.env` and replace mock providers before enabling external AI services. Keep API and UI bound to localhost behind an authenticated reverse proxy when sharing with a network. Back up the `data` volume before upgrades.
