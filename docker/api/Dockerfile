# checkov:skip=CKV_DOCKER_3:We didn't add non-root user yet
# checkov:skip=CKV_DOCKER_7:Latest version tag is required as part of docker bake
FROM poetry as prod-builder

WORKDIR /opt/src
COPY docker/api/pyproject.toml .
COPY docker/api/poetry.lock .
RUN poetry install --compile --no-cache

FROM python:3.11.3-alpine3.17 as prod

WORKDIR /opt/src
COPY --from=prod-builder /opt/src/.venv .venv
ENV PATH="/opt/src/.venv/bin:$PATH"

COPY src/api app
CMD ["uvicorn", "app.run:app", "--host", "0.0.0.0"]
HEALTHCHECK CMD wget --tries=1 --spider http://localhost:8000/actions/healthcheck || exit 1

FROM prod-builder as dev

WORKDIR /opt/src
RUN poetry install --compile --no-cache --with dev
