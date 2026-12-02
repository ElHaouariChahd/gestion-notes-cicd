# ---- Image de l'application "Gestionnaire de notes" (artefact du pipeline) ----
FROM python:3.12-slim

# Numéro de build Jenkins, affiché dans l'application et dans /health
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

LABEL org.opencontainers.image.title="gestion-notes" \
      org.opencontainers.image.authors="Chahd El Haouari" \
      org.opencontainers.image.version="${APP_VERSION}"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py notes.py ./
COPY templates/ templates/
COPY static/ static/

RUN useradd --create-home appuser
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
