# Fixture for the docker.yml self-test: two stages, a build argument.
FROM alpine:3.22 AS base
ARG VERSION=dev
RUN echo "$VERSION" > /version

FROM base AS app
CMD ["cat", "/version"]
