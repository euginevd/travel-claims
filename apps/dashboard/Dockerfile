# Build from the repo root: docker build -f apps/dashboard/Dockerfile .
FROM node:26.15.0-bookworm-slim@sha256:4a5807762790d6e489c993634938788d597859e636be4c5219f4f3690119ba2f AS build
# The same depth as the repo, so the lock file's ../../packages/web-core link resolves.
WORKDIR /web/apps/dashboard
COPY packages/web-core /web/packages/web-core
COPY apps/dashboard/package.json apps/dashboard/package-lock.json apps/dashboard/.npmrc ./
RUN npm ci
COPY apps/dashboard ./
# Only a local image offers the seeded handlers on its sign-in page.
ARG VITE_LOCAL_SIGN_IN=false
ENV VITE_LOCAL_SIGN_IN=$VITE_LOCAL_SIGN_IN
# AWS demo: the test-account buttons, signed in by the api through Cognito.
ARG VITE_TEST_SIGN_IN=false
ENV VITE_TEST_SIGN_IN=$VITE_TEST_SIGN_IN
# On AWS: the audience's Cognito client and region; empty means local sign-in.
ARG VITE_COGNITO_CLIENT_ID=
ARG VITE_COGNITO_REGION=
ENV VITE_COGNITO_CLIENT_ID=$VITE_COGNITO_CLIENT_ID VITE_COGNITO_REGION=$VITE_COGNITO_REGION
# On AWS: the project page's address for the header's back link; empty means the local one on port 5472.
ARG VITE_PROJECT_URL=
ENV VITE_PROJECT_URL=$VITE_PROJECT_URL
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.31.7-alpine@sha256:b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e
# Alpine's security fixes since the base image was built, as the Python images take Debian's (AGENTS.md 43).
USER root
RUN apk upgrade --no-cache
COPY apps/dashboard/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /web/apps/dashboard/dist /usr/share/nginx/html
USER 101
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s CMD ["wget", "-qO-", "http://127.0.0.1:8080/"]
