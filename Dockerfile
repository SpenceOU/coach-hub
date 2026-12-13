FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Cloud Run sets PORT (8080). Locally docker-compose maps it to 5000.
ENV PORT=8080 DATABASE=/tmp/coachhub.db
CMD exec gunicorn --bind 0.0.0.0:${PORT} --workers 1 --access-logfile - --error-logfile - "coachhub:create_app()"
