# checkov:skip=CKV_DOCKER_2:This is utility image that doesn't offer healtcheck.
# checkov:skip=CKV_DOCKER_3:It is non-trival to configure non-root user due to required project mount.
# checkov:skip=CKV_DOCKER_7:Latest version tag is required as part of docker bake.
FROM poetry

# required by pre-commit-hook dependencies
RUN apk add --no-cache gcc musl-dev python3-dev

WORKDIR /usr/bin
RUN apk add --no-cache git bash

COPY terraform/.terraform-version src/
RUN TF_VERSION=$(cat src/.terraform-version) && \
    wget -q https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_amd64.zip && \
    unzip terraform_${TF_VERSION}_linux_amd64.zip && \
    rm terraform_${TF_VERSION}_linux_amd64.zip

ENV TFLINT_VERSION="0.45.0"
RUN wget -q https://github.com/terraform-linters/tflint/releases/download/v${TFLINT_VERSION}/tflint_linux_amd64.zip && \
    unzip tflint_linux_amd64.zip && \
    rm tflint_linux_amd64.zip

ENV TFSEC_VERSION="1.28.1"
RUN wget -q https://github.com/aquasecurity/tfsec/releases/download/v${TFSEC_VERSION}/tfsec_${TFSEC_VERSION}_linux_amd64.tar.gz && \
    tar xzf tfsec_${TFSEC_VERSION}_linux_amd64.tar.gz && \
    rm tfsec_${TFSEC_VERSION}_linux_amd64.tar.gz

WORKDIR /opt/src
COPY docker/tools/pyproject.toml .
COPY docker/tools/poetry.lock .
RUN poetry install --compile --no-cache
ENV PATH="/opt/src/.venv/bin:$PATH"
