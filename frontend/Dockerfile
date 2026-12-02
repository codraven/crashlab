FROM node:22-bookworm-slim AS build
WORKDIR /app
RUN --mount=type=bind,source=.,target=/source \
    cp /source/package*.json /source/angular.json /source/tsconfig*.json . \
    && cp -r /source/public /source/src . \
    && npm ci --no-audit --no-fund \
    && npm run build \
    && rm -rf node_modules .angular /root/.npm

FROM nginx:1.28-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/frontend/browser /usr/share/nginx/html
