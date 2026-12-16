# Vastu View by Anvi Developers

Vastu View by Anvi Developers is a Python application for plot geometry,
orientation, Vastu analysis, floor-plan visualization, and PDF report
generation. It includes a FastAPI backend, a static browser-based frontend,
and a calculation engine.

## Run locally

Requires Python 3.11 or newer.

```bash
cd mahavaastu-engine-v11
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Open the application at <http://127.0.0.1:8000/>. Interactive API
documentation is available at <http://127.0.0.1:8000/docs>, and the health
endpoint is <http://127.0.0.1:8000/api/v1/health>.

Alternatively, run `scripts/run_local.sh` from `mahavaastu-engine-v11`.

## Build and run with Docker

Run these commands from the repository root:

```bash
docker build --no-cache -t mahavaastu-planner .
docker run --rm --name mahavaastu-planner \
  -p 8000:8000 \
  -v mahavaastu-reports:/app/generated-private-reports \
  mahavaastu-planner
```

Then open <http://localhost:8000/>. The container listens on port `8000`; when
deploying to a container platform, configure it to route traffic to that port.
The named volume keeps generated PDF reports when the container is replaced.

### Deploy to Render with Docker

Create a Render Web Service and select **Docker** as the runtime. Keep
**Root Directory** empty so Render uses the repository root, where the
Dockerfile and its build context are located. Leave **Build Command** and
**Start Command** empty; Render builds and starts the Dockerfile. The container
uses Render's `PORT` environment variable (defaulting to `8000` for local runs).

## Deployment notes

Projects and analysis results are currently stored in process memory, so they
are lost when the container restarts and are not shared between replicas.
Use durable shared storage before running multiple replicas or relying on saved
projects. Before exposing the service publicly, configure appropriate
authentication and restrict the API's current permissive CORS policy.

## Tests

```bash
cd mahavaastu-engine-v11
python -m pip install -r requirements.txt
python -m pytest -q 
```
