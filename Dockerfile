# Coach Hub container image.
# Base image: small official Python image to keep the build and deploy fast.
FROM python:3.12-slim

# Do not write .pyc files, and send Python output straight to the logs
# (Cloud Run collects stdout/stderr, so unbuffered output shows up right away).
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

# Copy requirements first so Docker can cache the pip install layer.
# The layer is only rebuilt when requirements.txt changes, not on every code change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code (files listed in .dockerignore are left out).
COPY . .

# Cloud Run sets PORT (8080). Locally docker-compose maps it to 5000.
# DATABASE points at /tmp because the container filesystem is writable there;
# data resets when Cloud Run starts a new instance (see README, Known Limitations).
# No secrets are baked into the image: SECRET_KEY is passed in at runtime.
ENV PORT=8080 DATABASE=/tmp/coachhub.db

# gunicorn is the production web server (not the Flask dev server).
# One worker is enough for SQLite; access and error logs go to stdout for Cloud Run Logs.
CMD exec gunicorn --bind 0.0.0.0:${PORT} --workers 1 --access-logfile - --error-logfile - "coachhub:create_app()"
