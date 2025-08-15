target "poetry" {
  dockerfile = "docker/poetry.Dockerfile"
}

target "tools" {
  contexts = {
    poetry = "target:poetry"
  }
  dockerfile = "docker/tools/Dockerfile"
  tags = ["tools:latest"]
}

target "api" {
  contexts = {
    poetry = "target:poetry"
  }
  dockerfile = "docker/api/Dockerfile"
  target = "prod"
  tags = ["api:latest"]
}

target "api-dev" {
  contexts = {
    poetry = "target:poetry"
  }
  dockerfile = "docker/api/Dockerfile"
  target = "dev"
  tags = ["api-dev:latest"]
}

target "ui" {
  dockerfile = "docker/ui/Dockerfile"
  target = "prod"
  tags = ["ui:latest"]
}

target "ui-dev" {
  dockerfile = "docker/ui/Dockerfile"
  target = "dev"
  tags = ["ui-dev:latest"]
}
