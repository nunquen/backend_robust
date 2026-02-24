ARG PYTHON_VERSION=3.13.9

FROM python:${PYTHON_VERSION} AS poetry

ENV PYTHONUNBUFFERED=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    POETRY_CACHE_DIR='/var/cache/pypoetry' \
    POETRY_HOME='/usr/local'

RUN (ln -sf $(which python3) /usr/local/bin/python || \
     ln -sf /usr/local/bin/python3 /usr/local/bin/python || \
     ln -sf /usr/bin/python3 /usr/local/bin/python) && \
    python --version

RUN curl -sSL https://install.python-poetry.org | python3

FROM poetry AS env_ready

WORKDIR /opt

COPY pyproject.toml /opt/

RUN poetry install --only main --no-interaction --no-ansi --no-root

FROM env_ready AS final

COPY . /opt/
EXPOSE 3001

ENTRYPOINT ["/opt/entrypoint.sh"]
CMD ["api", "--host=0.0.0.0", "--port=3001"]
