# ESOF401 Final Project - From Code to Production

Small **Notes service** (Python/Flask) packaged with **Docker**, built/tested/packaged by **GitHub Actions**, monitored with **Prometheus + Grafana**, and (bonus) logged with **Grafana Loki + Promtail**.

Student: KAWTHAR BACHA - 20232022046

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/health` | status of the app |
| GET | `/metrics` | Prometheus metrics |
| GET/POST | `/notes` | list / create notes |
| GET | `/notes/<id>` | get one note (404 -> ERROR log) |
| GET | `/slow` | random 0.5-2 s delay (WARNING log) |

Logs are JSON lines: `{"time":..., "level":"INFO", "message":..., "student_id":...}`

## Run everything
```bash
git clone https://github.com/<your-user>/esof401-deploy-observe.git
cd esof401-deploy-observe
export STUDENT_NAME="Your Name" STUDENT_ID="12345678"   # Windows PowerShell: $env:STUDENT_ID="12345678"
docker compose up --build -d
```
| Service | URL |
|---|---|
| App | http://localhost:5000/health |
| Prometheus | http://localhost:9090 (Status > Targets) |
| Grafana | http://localhost:3000 (admin / admin, dashboard "ESOF401 ...") |
| Loki (via Grafana > Explore) | datasource *Loki* |

## Generate traffic
```bash
./traffic.sh            # normal requests, 404/400 errors, slow requests
```

## Run the tests locally
```bash
pip install -r app/requirements.txt pytest
python -m pytest -v
```

## Search logs in Grafana (Explore > Loki)
- All logs: `{job="notes-app"}`
- Only errors: `{job="notes-app", level="ERROR"}`
- Text search: `{job="notes-app"} |= "not found"`

## CI/CD
`.github/workflows/ci.yml`: **build -> test -> package** (Docker image pushed to GitHub Container Registry on `main`).

## Stop
```bash
docker compose down -v
```
No secrets are stored in the repository (Grafana password via env var, registry login via `GITHUB_TOKEN`).
