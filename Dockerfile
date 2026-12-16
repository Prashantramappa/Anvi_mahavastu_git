FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    PORT=8000

WORKDIR /app

COPY mahavaastu-engine-v11/requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app \
    && useradd --system --gid app --create-home app \
    && mkdir -p /app/generated-private-reports /tmp/matplotlib \
    && chown -R app:app /app /tmp/matplotlib

COPY --chown=app:app mahavaastu-engine-v11/backend ./backend
COPY --chown=app:app mahavaastu-engine-v11/mahavaastu_engine ./mahavaastu_engine
COPY --chown=app:app mahavaastu-engine-v11/frontend ./frontend

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request; port = os.environ.get('PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/api/v1/health', timeout=5)"]

CMD ["sh", "-c", "exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
