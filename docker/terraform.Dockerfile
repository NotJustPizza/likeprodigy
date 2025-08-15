FROM python:3.11.3-alpine3.17

WORKDIR /usr/bin

# https://github.com/tenable/terrascan/releases
ENV TERRASCAN_VERSION="1.19.1"
RUN wget -q https://github.com/tenable/terrascan/releases/download/v${TERRASCAN_VERSION}/terrascan_${TERRASCAN_VERSION}_Linux_x86_64.tar.gz && \
    tar xzf terrascan_${TERRASCAN_VERSION}_Linux_x86_64.tar.gz && \
    rm terrascan_${TERRASCAN_VERSION}_Linux_x86_64.tar.gz

# https://github.com/hashicorp/terraform/releases
ENV TF_VERSION="1.7.5"
RUN wget -q https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_amd64.zip && \
    unzip terraform_${TF_VERSION}_linux_amd64.zip && \
    rm terraform_${TF_VERSION}_linux_amd64.zip

# https://github.com/terraform-linters/tflint/releases
ENV TFLINT_VERSION="0.50.3"
RUN wget -q https://github.com/terraform-linters/tflint/releases/download/v${TFLINT_VERSION}/tflint_linux_amd64.zip && \
    unzip tflint_linux_amd64.zip && \
    rm tflint_linux_amd64.zip

# https://github.com/aquasecurity/trivy/releases
ENV TRIVY_VERSION="0.49.1"
RUN wget -q https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz && \
    tar xzf trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz && \
    rm trivy_${TRIVY_VERSION}_Linux-64bit.tar.gz

HEALTHCHECK NONE
