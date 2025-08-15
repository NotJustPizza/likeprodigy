# checkov:skip=CKV_DOCKER_3:We didn't add non-root user yet
FROM node:20.2.0-alpine3.17 as base

WORKDIR /opt/src
COPY docker/ui/package.json .
COPY docker/ui/package-lock.json .
RUN npm clean-install --omit=dev

FROM base as prod

WORKDIR /opt/src
COPY src/ui .
RUN npm run build

CMD ["npm", "start"]
HEALTHCHECK CMD wget --tries=1 --spider http://localhost:3000 || exit 1

FROM base as dev

WORKDIR /opt/src
RUN npm clean-install

CMD ["npm", "run"]
