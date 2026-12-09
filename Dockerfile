FROM docker.io/library/python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check && useradd -m app
COPY manage.py .
COPY config config
COPY apps apps
COPY templates templates
COPY static static
USER app
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "config.asgi:application"]
