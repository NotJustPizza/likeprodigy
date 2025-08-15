# checkov:skip=CKV_DOCKER_2:This is base image that doesn't offer healtcheck.
# checkov:skip=CKV_DOCKER_3:It is non-trival to configure non-root user due to required project mount.
FROM python:3.11.3-alpine3.17 as poetry

WORKDIR /opt/poetry
ENV POETRY_VERSION="1.4.1"
ENV POETRY_HOME="/opt/poetry"
ENV PATH="$PATH:$POETRY_HOME/bin"
ENV POETRY_VIRTUALENVS_PATH="$POETRY_HOME/venvs"
RUN wget -q https://install.python-poetry.org -O install-poetry.py
RUN python3 install-poetry.py
RUN poetry config virtualenvs.in-project true
RUN poetry config virtualenvs.options.always-copy true
RUN poetry config virtualenvs.options.no-pip true
ENV PATH="/opt/src/.venv/bin:$PATH"
