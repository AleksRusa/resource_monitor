FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    curl \
 && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml poetry.lock ./

RUN pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry install --no-root

COPY . .

EXPOSE 8000

VOLUME /my_volume

ENV PYTHONPATH="/app:${PYTHONPATH}"

RUN groupadd -g 1000 app && useradd -m -u 1000 -g 1000 app \
  && chown -R app:app /app

USER app