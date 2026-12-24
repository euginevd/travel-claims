# web: every web app in one nginx, each on its own port, for a laptop. Build from the repo root:
#   docker build -f deploy/container/web/Dockerfile .
# Each app keeps its own nginx.conf, so each still forwards only its own api routes. AWS and Kubernetes builds
# each app apart.
FROM node:26.15.0-bookworm-slim@sha256:4a5807762790d6e489c993634938788d597859e636be4c5219f4f3690119ba2f AS node
# The same depth as the repo, so the lock files' ../../packages/web-core link resolves.
COPY packages/web-core /web/packages/web-core
# Only a local image offers the test accounts on its sign-in pages.
ARG VITE_LOCAL_SIGN_IN=false
ENV VITE_LOCAL_SIGN_IN=$VITE_LOCAL_SIGN_IN
ARG VITE_PROJECT_URL=
ENV VITE_PROJECT_URL=$VITE_PROJECT_URL

FROM node AS portal
WORKDIR /web/apps/portal
COPY apps/portal/package.json apps/portal/package-lock.json apps/portal/.npmrc ./
RUN npm ci
COPY apps/portal ./
RUN npm run build

FROM node AS dashboard
WORKDIR /web/apps/dashboard
COPY apps/dashboard/package.json apps/dashboard/package-lock.json apps/dashboard/.npmrc ./
RUN npm ci
COPY apps/dashboard ./
RUN npm run build

FROM node AS console
WORKDIR /web/apps/console
COPY apps/console/package.json apps/console/package-lock.json apps/console/.npmrc ./
RUN npm ci
COPY apps/console ./
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.31.7-alpine@sha256:b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e
# Alpine's security fixes since the base image was built.
USER root
RUN apk upgrade --no-cache && rm /etc/nginx/conf.d/default.conf
COPY apps/home/nginx.conf /etc/nginx/conf.d/home.conf
COPY apps/portal/nginx.conf /etc/nginx/conf.d/portal.conf
COPY apps/dashboard/nginx.conf /etc/nginx/conf.d/dashboard.conf
COPY apps/console/nginx.conf /etc/nginx/conf.d/console.conf
# Each app's own port and folder. The build fails if a config isn't the shape this expects.
RUN set -e; for site in home:8080 portal:8081 dashboard:8082 console:8083; do \
  app="${site%%:*}"; port="${site##*:}"; conf="/etc/nginx/conf.d/$app.conf"; \
  sed -i -e "s#listen 8080;#listen $port;#" -e "s#root /usr/share/nginx/html;#root /usr/share/nginx/$app;#" "$conf"; \
  grep -q "listen $port;" "$conf"; grep -q "root /usr/share/nginx/$app;" "$conf"; \
  done
COPY apps/home/index.html apps/home/styles.css apps/home/app.js apps/home/icon.svg /usr/share/nginx/home/
COPY apps/home/fonts /usr/share/nginx/home/fonts
COPY apps/home/img /usr/share/nginx/home/img
COPY apps/home/media /usr/share/nginx/home/media
COPY --from=portal /web/apps/portal/dist /usr/share/nginx/portal
COPY --from=dashboard /web/apps/dashboard/dist /usr/share/nginx/dashboard
COPY --from=console /web/apps/console/dist /usr/share/nginx/console
USER 101
EXPOSE 8080 8081 8082 8083
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --start-interval=1s CMD ["sh", "-c", "for port in 8080 8081 8082 8083; do wget -qO /dev/null http://127.0.0.1:$port/ || exit 1; done"]
